"""SMED (Single Minute Exchange of Die) analysis engine for changeover optimization."""

from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum


class ActivityType(Enum):
    """Activity classification for SMED analysis."""
    INTERNAL = "internal"  # Machine must be stopped
    EXTERNAL = "external"  # Can run while machine operates


@dataclass
class ChangeoverActivity:
    """Represents a single activity in a changeover sequence."""
    activity_id: str
    name: str
    duration_seconds: int
    activity_type: str  # 'internal' or 'external'
    can_parallelize: bool
    required_resources: List[str]
    
    def __post_init__(self) -> None:
        """Validate activity data."""
        if self.duration_seconds < 0:
            raise ValueError("Duration must be non-negative")
        if self.activity_type not in [ActivityType.INTERNAL.value, ActivityType.EXTERNAL.value]:
            raise ValueError(f"Invalid activity type: {self.activity_type}")


@dataclass
class ChangeoverSequence:
    """Represents an optimized changeover sequence."""
    product_from: str
    product_to: str
    activities: List[ChangeoverActivity]
    total_time: int
    critical_path: List[str]
    parallel_opportunities: int = 0
    estimated_savings_seconds: int = 0


class SMEDAnalyzer:
    """SMED analysis engine for changeover optimization.
    
    Analyzes changeover processes to identify opportunities for reduction
    through external activity conversion and parallelization.
    """
    
    def __init__(self) -> None:
        """Initialize the SMED analyzer."""
        self.analysis_history: List[ChangeoverSequence] = []
    
    def analyze_sequence(self, activities: List[ChangeoverActivity]) -> dict:
        """Analyze changeover activities and classify them.
        
        Args:
            activities: List of changeover activities
            
        Returns:
            Dictionary with breakdown of internal/external activities
        """
        internal_activities = []
        external_activities = []
        internal_time = 0
        external_time = 0
        
        for activity in activities:
            if activity.activity_type == ActivityType.INTERNAL.value:
                internal_activities.append(activity)
                internal_time += activity.duration_seconds
            else:
                external_activities.append(activity)
                external_time += activity.duration_seconds
        
        return {
            "internal_activities": internal_activities,
            "external_activities": external_activities,
            "internal_time_seconds": internal_time,
            "external_time_seconds": external_time,
            "total_time_seconds": internal_time + external_time,
            "machine_downtime_seconds": internal_time,
        }
    
    def convert_to_external(self, sequence: List[ChangeoverActivity]) -> List[ChangeoverActivity]:
        """Convert internal activities to external where possible.
        
        Args:
            sequence: List of activities to optimize
            
        Returns:
            Modified sequence with converted activities
        """
        converted = []
        for activity in sequence:
            if (activity.activity_type == ActivityType.INTERNAL.value and 
                activity.can_parallelize):
                # Convert to external activity
                converted_activity = ChangeoverActivity(
                    activity_id=activity.activity_id,
                    name=activity.name,
                    duration_seconds=activity.duration_seconds,
                    activity_type=ActivityType.EXTERNAL.value,
                    can_parallelize=activity.can_parallelize,
                    required_resources=activity.required_resources,
                )
                converted.append(converted_activity)
            else:
                converted.append(activity)
        return converted
    
    def parallelize_activities(self, sequence: List[ChangeoverActivity]) -> tuple:
        """Identify and organize parallelizable activities.
        
        Args:
            sequence: List of activities to parallelize
            
        Returns:
            Tuple of (activity groups, total parallel time)
        """
        parallelizable = []
        sequential = []
        
        for activity in sequence:
            if activity.can_parallelize:
                parallelizable.append(activity)
            else:
                sequential.append(activity)
        
        # Group parallelizable activities
        if parallelizable:
            max_parallel_time = max(a.duration_seconds for a in parallelizable)
        else:
            max_parallel_time = 0
        
        activity_groups = [sequential] + ([parallelizable] if parallelizable else [])
        return activity_groups, max_parallel_time
    
    def compute_critical_path(self, sequence: List[ChangeoverActivity]) -> List[str]:
        """Compute critical path for minimum changeover time.
        
        Args:
            sequence: List of activities
            
        Returns:
            List of activity IDs on critical path
        """
        if not sequence:
            return []
        
        # Simplified critical path: sequential non-external activities
        critical = []
        for activity in sequence:
            if activity.activity_type == ActivityType.INTERNAL.value:
                critical.append(activity.activity_id)
        
        return critical if critical else [sequence[0].activity_id]
    
    def recommend_sequence(self, product_from: str, product_to: str, 
                          activities: List[ChangeoverActivity]) -> ChangeoverSequence:
        """Generate optimized changeover sequence with recommendations.
        
        Args:
            product_from: Source product SKU
            product_to: Target product SKU
            activities: List of changeover activities
            
        Returns:
            Optimized ChangeoverSequence with calculated savings
        """
        # Analyze original sequence
        analysis = self.analyze_sequence(activities)
        original_downtime = analysis["machine_downtime_seconds"]
        
        # Convert activities
        converted_activities = self.convert_to_external(activities)
        converted_analysis = self.analyze_sequence(converted_activities)
        
        # Parallelize remaining internal activities
        activity_groups, parallel_time = self.parallelize_activities(converted_activities)
        
        # Calculate optimized time
        internal_only = [a for a in converted_activities 
                        if a.activity_type == ActivityType.INTERNAL.value]
        optimized_time = sum(a.duration_seconds for a in internal_only)
        
        # Compute critical path
        critical_path = self.compute_critical_path(converted_activities)
        
        # Calculate savings
        savings = original_downtime - optimized_time
        savings_percentage = (savings / original_downtime * 100) if original_downtime > 0 else 0
        
        # Create optimized sequence
        sequence = ChangeoverSequence(
            product_from=product_from,
            product_to=product_to,
            activities=converted_activities,
            total_time=analysis["total_time_seconds"],
            critical_path=critical_path,
            parallel_opportunities=len([a for a in converted_activities if a.can_parallelize]),
            estimated_savings_seconds=int(savings),
        )
        
        self.analysis_history.append(sequence)
        return sequence
    
    def get_analysis_summary(self) -> dict:
        """Get summary of all analyses performed.
        
        Returns:
            Dictionary with analysis statistics
        """
        if not self.analysis_history:
            return {"total_sequences": 0, "total_savings_seconds": 0}
        
        total_savings = sum(s.estimated_savings_seconds for s in self.analysis_history)
        return {
            "total_sequences": len(self.analysis_history),
            "total_savings_seconds": total_savings,
            "average_savings_seconds": total_savings / len(self.analysis_history),
        }
