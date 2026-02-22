"""Unit tests for SMED analyzer module."""

import sys
sys.path.insert(0, '../src')

from changeover.smed_analyzer import SMEDAnalyzer, ChangeoverActivity, ActivityType


def test_changeover_activity_creation():
    """Test creating a changeover activity."""
    activity = ChangeoverActivity(
        activity_id="A1",
        name="Install die",
        duration_seconds=300,
        activity_type="internal",
        can_parallelize=False,
        required_resources=["technician"],
    )
    assert activity.activity_id == "A1"
    assert activity.duration_seconds == 300
    assert activity.activity_type == "internal"


def test_activity_validation():
    """Test that invalid activities raise errors."""
    try:
        ChangeoverActivity(
            activity_id="A1",
            name="Test",
            duration_seconds=-100,
            activity_type="internal",
            can_parallelize=False,
            required_resources=[],
        )
        assert False, "Should have raised ValueError"
    except ValueError:
        pass


def test_analyze_sequence():
    """Test sequence analysis."""
    analyzer = SMEDAnalyzer()
    
    activities = [
        ChangeoverActivity("A1", "Remove old", 180, "internal", False, []),
        ChangeoverActivity("A2", "Prepare new", 120, "external", True, []),
        ChangeoverActivity("A3", "Install new", 240, "internal", False, []),
    ]
    
    result = analyzer.analyze_sequence(activities)
    assert result["internal_time_seconds"] == 180 + 240
    assert result["external_time_seconds"] == 120
    assert result["machine_downtime_seconds"] == 180 + 240


def test_convert_to_external():
    """Test converting internal to external activities."""
    analyzer = SMEDAnalyzer()
    
    activities = [
        ChangeoverActivity("A1", "Task1", 180, "internal", True, []),
        ChangeoverActivity("A2", "Task2", 120, "internal", False, []),
    ]
    
    converted = analyzer.convert_to_external(activities)
    assert converted[0].activity_type == "external"
    assert converted[1].activity_type == "internal"


def test_parallelize_activities():
    """Test activity parallelization."""
    analyzer = SMEDAnalyzer()
    
    activities = [
        ChangeoverActivity("A1", "Task1", 100, "internal", True, []),
        ChangeoverActivity("A2", "Task2", 200, "internal", True, []),
        ChangeoverActivity("A3", "Task3", 150, "internal", False, []),
    ]
    
    groups, parallel_time = analyzer.parallelize_activities(activities)
    assert len(groups) >= 1
    assert parallel_time > 0


def test_compute_critical_path():
    """Test critical path computation."""
    analyzer = SMEDAnalyzer()
    
    activities = [
        ChangeoverActivity("A1", "Task1", 180, "internal", False, []),
        ChangeoverActivity("A2", "Task2", 120, "external", True, []),
        ChangeoverActivity("A3", "Task3", 240, "internal", False, []),
    ]
    
    path = analyzer.compute_critical_path(activities)
    assert "A1" in path or "A3" in path


def test_recommend_sequence():
    """Test full sequence recommendation."""
    analyzer = SMEDAnalyzer()
    
    activities = [
        ChangeoverActivity("A1", "Remove", 180, "internal", False, []),
        ChangeoverActivity("A2", "Install", 240, "internal", True, []),
    ]
    
    sequence = analyzer.recommend_sequence("ProdA", "ProdB", activities)
    assert sequence.product_from == "ProdA"
    assert sequence.product_to == "ProdB"
    assert sequence.estimated_savings_seconds >= 0
    assert len(sequence.critical_path) > 0


def test_analysis_summary():
    """Test getting analysis summary."""
    analyzer = SMEDAnalyzer()
    
    # Perform multiple analyses
    activities = [
        ChangeoverActivity("A1", "Task", 200, "internal", True, []),
    ]
    
    analyzer.recommend_sequence("A", "B", activities)
    analyzer.recommend_sequence("B", "C", activities)
    
    summary = analyzer.get_analysis_summary()
    assert summary["total_sequences"] == 2
    assert summary["average_savings_seconds"] >= 0


if __name__ == "__main__":
    print("Running SMED analyzer tests...")
    test_changeover_activity_creation()
    print("✓ test_changeover_activity_creation")
    
    test_activity_validation()
    print("✓ test_activity_validation")
    
    test_analyze_sequence()
    print("✓ test_analyze_sequence")
    
    test_convert_to_external()
    print("✓ test_convert_to_external")
    
    test_parallelize_activities()
    print("✓ test_parallelize_activities")
    
    test_compute_critical_path()
    print("✓ test_compute_critical_path")
    
    test_recommend_sequence()
    print("✓ test_recommend_sequence")
    
    test_analysis_summary()
    print("✓ test_analysis_summary")
    
    print("\nAll tests passed!")
