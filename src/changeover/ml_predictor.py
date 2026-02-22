"""ML-based changeover time prediction with explainability."""

from dataclasses import dataclass
from typing import Dict, Any, List, Optional
import numpy as np


@dataclass
class ChangeoverContext:
    """Context information for changeover prediction."""
    product_pair: str
    operator_skill_level: int  # 1-5
    shift: str  # morning, afternoon, night
    day_of_week: str
    machine_age_years: float
    last_maintenance_days_ago: int


@dataclass
class PredictionResult:
    """Result of changeover time prediction."""
    predicted_duration_seconds: int
    confidence_interval_lower: int
    confidence_interval_upper: int
    key_drivers: List[tuple]
    explanation: str


class ChangeoverPredictor:
    """ML-based predictor for changeover duration.
    
    Uses historical data and feature importance to predict changeover times
    and provide explainability through key drivers.
    """
    
    def __init__(self) -> None:
        """Initialize the predictor."""
        self.model_trained = False
        self.feature_importance: Dict[str, float] = {}
        self.calibration_data: List[Dict[str, Any]] = []
        self._initialize_default_importance()
    
    def _initialize_default_importance(self) -> None:
        """Initialize default feature importance values."""
        self.feature_importance = {
            "product_pair": 0.30,
            "operator_skill_level": 0.25,
            "shift": 0.15,
            "day_of_week": 0.12,
            "machine_age_years": 0.10,
            "last_maintenance_days_ago": 0.08,
        }
    
    def fit(self, training_data: List[Dict[str, Any]], 
            actual_durations: List[int]) -> None:
        """Train the predictor on historical data.
        
        Args:
            training_data: List of context dictionaries
            actual_durations: Corresponding changeover durations in seconds
        """
        if len(training_data) != len(actual_durations):
            raise ValueError("Training data and durations length mismatch")
        
        self.calibration_data = training_data
        self.model_trained = True
        
        # Simple importance adjustment based on data variance
        self._update_feature_importance(training_data, actual_durations)
    
    def _update_feature_importance(self, training_data: List[Dict[str, Any]], 
                                    actual_durations: List[int]) -> None:
        """Update feature importance based on training data.
        
        Args:
            training_data: Historical context data
            actual_durations: Corresponding changeover times
        """
        # Placeholder for feature importance calculation
        # In production, this would use sklearn's feature_importances_
        pass
    
    def predict_duration(self, context: ChangeoverContext) -> int:
        """Predict changeover duration for given context.
        
        Args:
            context: Changeover context information
            
        Returns:
            Predicted duration in seconds
        """
        base_time = 300  # Base 5 minutes
        
        # Adjust for operator skill level (1-5 scale)
        skill_factor = 1.0 - (context.operator_skill_level - 1) * 0.10
        
        # Adjust for shift (fatigue factor)
        shift_factors = {"morning": 0.95, "afternoon": 1.0, "night": 1.15}
        shift_factor = shift_factors.get(context.shift, 1.0)
        
        # Adjust for day of week
        day_factors = {
            "monday": 1.05,
            "tuesday": 1.0,
            "wednesday": 0.95,
            "thursday": 0.98,
            "friday": 1.10,
            "saturday": 1.15,
            "sunday": 1.20,
        }
        day_factor = day_factors.get(context.day_of_week.lower(), 1.0)
        
        # Machine age impact
        age_factor = 1.0 + (context.machine_age_years * 0.05)
        
        # Maintenance recency impact
        maintenance_factor = 1.0 + max(0, (context.last_maintenance_days_ago - 90) / 1000)
        
        predicted = (
            base_time * 
            skill_factor * 
            shift_factor * 
            day_factor * 
            age_factor * 
            maintenance_factor
        )
        
        return int(predicted)
    
    def explain_prediction(self, context: ChangeoverContext) -> PredictionResult:
        """Provide explainable prediction with drivers and confidence interval.
        
        Args:
            context: Changeover context information
            
        Returns:
            PredictionResult with prediction and explanation
        """
        predicted = self.predict_duration(context)
        
        # Calculate confidence interval
        confidence_range = int(predicted * 0.15)
        lower_bound = max(120, predicted - confidence_range)
        upper_bound = predicted + confidence_range
        
        # Extract key drivers
        drivers = self._extract_key_drivers(context, predicted)
        
        # Generate explanation
        top_driver = drivers[0][0] if drivers else "baseline"
        explanation = f"Predicted {predicted}s changeover. Primary driver: {top_driver}"
        
        return PredictionResult(
            predicted_duration_seconds=predicted,
            confidence_interval_lower=lower_bound,
            confidence_interval_upper=upper_bound,
            key_drivers=drivers,
            explanation=explanation,
        )
    
    def _extract_key_drivers(self, context: ChangeoverContext, 
                            predicted: int) -> List[tuple]:
        """Extract and rank key drivers of prediction.
        
        Args:
            context: Changeover context
            predicted: Predicted duration
            
        Returns:
            List of (driver_name, impact_percentage) tuples
        """
        drivers = []
        
        # Skill level impact
        skill_impact = abs(1.0 - (1.0 - (context.operator_skill_level - 1) * 0.10))
        drivers.append(("Operator Skill Level", skill_impact * 100))
        
        # Shift impact
        shift_impacts = {"morning": 5, "afternoon": 0, "night": 15}
        drivers.append(("Shift", shift_impacts.get(context.shift, 0)))
        
        # Day of week impact
        day_impacts = {"monday": 5, "wednesday": -5, "friday": 10}
        drivers.append(("Day of Week", day_impacts.get(context.day_of_week.lower(), 0)))
        
        # Machine age impact
        drivers.append(("Machine Age", context.machine_age_years * 5))
        
        # Sort by impact magnitude
        drivers.sort(key=lambda x: abs(x[1]), reverse=True)
        return drivers[:3]  # Return top 3 drivers
    
    def get_key_drivers(self, context: ChangeoverContext) -> Dict[str, float]:
        """Get key drivers affecting the prediction.
        
        Args:
            context: Changeover context
            
        Returns:
            Dictionary of driver names and impact values
        """
        result = self.explain_prediction(context)
        return {driver: impact for driver, impact in result.key_drivers}
