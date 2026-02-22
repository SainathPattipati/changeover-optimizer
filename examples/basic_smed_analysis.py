"""Example: Basic SMED analysis for a fictional changeover scenario."""

import sys
sys.path.insert(0, '../src')

from changeover.smed_analyzer import SMEDAnalyzer, ChangeoverActivity
from changeover.ml_predictor import ChangeoverPredictor, ChangeoverContext
from changeover.sequence_planner import SequencePlanner, ProductionOrder


def main():
    """Run basic SMED analysis example."""
    print("=" * 60)
    print("Manufacturing Changeover Optimization - SMED Analysis Example")
    print("=" * 60)
    
    # Initialize analyzer
    analyzer = SMEDAnalyzer()
    
    # Create sample changeover activities
    activities = [
        ChangeoverActivity(
            activity_id="A1",
            name="Disassemble old die",
            duration_seconds=180,
            activity_type="internal",
            can_parallelize=False,
            required_resources=["technician"],
        ),
        ChangeoverActivity(
            activity_id="A2",
            name="Prepare new die",
            duration_seconds=120,
            activity_type="external",
            can_parallelize=True,
            required_resources=["technician"],
        ),
        ChangeoverActivity(
            activity_id="A3",
            name="Install new die",
            duration_seconds=240,
            activity_type="internal",
            can_parallelize=False,
            required_resources=["technician", "forklift"],
        ),
        ChangeoverActivity(
            activity_id="A4",
            name="Calibrate machine",
            duration_seconds=300,
            activity_type="internal",
            can_parallelize=True,
            required_resources=["technician"],
        ),
        ChangeoverActivity(
            activity_id="A5",
            name="Test run",
            duration_seconds=120,
            activity_type="internal",
            can_parallelize=False,
            required_resources=["operator"],
        ),
    ]
    
    # Perform SMED analysis
    print("\n1. Analyzing Changeover Sequence (Product A -> Product B)")
    print("-" * 60)
    sequence = analyzer.recommend_sequence("ProductA", "ProductB", activities)
    
    print(f"Original downtime: {300 + 240 + 300 + 120}s (10 min)")
    print(f"Optimized downtime: {sequence.total_time}s")
    print(f"Estimated savings: {sequence.estimated_savings_seconds}s")
    print(f"Critical path activities: {sequence.critical_path}")
    print(f"Parallel opportunities: {sequence.parallel_opportunities}")
    
    # ML-based prediction
    print("\n2. ML-based Changeover Time Prediction")
    print("-" * 60)
    predictor = ChangeoverPredictor()
    
    context = ChangeoverContext(
        product_pair="A->B",
        operator_skill_level=4,
        shift="morning",
        day_of_week="Wednesday",
        machine_age_years=5.5,
        last_maintenance_days_ago=45,
    )
    
    result = predictor.explain_prediction(context)
    print(f"Predicted duration: {result.predicted_duration_seconds}s")
    print(f"Confidence interval: {result.confidence_interval_lower}s - {result.confidence_interval_upper}s")
    print(f"Explanation: {result.explanation}")
    print("Key drivers:")
    for driver, impact in result.key_drivers:
        print(f"  - {driver}: {impact:.1f}%")
    
    # Production sequence optimization
    print("\n3. Optimal Production Sequence Planning")
    print("-" * 60)
    
    orders = [
        ProductionOrder("O1", "ProductA", 1000, 2, "2026-02-25"),
        ProductionOrder("O2", "ProductB", 500, 1, "2026-02-24"),
        ProductionOrder("O3", "ProductC", 750, 3, "2026-02-26"),
        ProductionOrder("O4", "ProductA", 800, 4, "2026-02-27"),
    ]
    
    # Changeover matrix (seconds between product changes)
    changeover_matrix = {
        "ProductA": {"ProductB": 480, "ProductC": 600},
        "ProductB": {"ProductA": 480, "ProductC": 300},
        "ProductC": {"ProductA": 600, "ProductB": 300},
    }
    
    planner = SequencePlanner()
    optimized_sequence = planner.plan_optimal_sequence(orders, changeover_matrix)
    
    print("Optimized production sequence:")
    for i, order in enumerate(optimized_sequence, 1):
        print(f"  {i}. {order.product_sku} (Order {order.order_id}, {order.quantity} units)")
    
    summary = planner.get_optimization_summary()
    print(f"\nTotal changeover time: {summary['average_changeover_seconds']:.0f}s")
    print(f"Potential cost savings: ~${summary['average_changeover_seconds'] * 0.5:.2f}")
    
    # Analysis summary
    print("\n4. Overall Analysis Summary")
    print("-" * 60)
    analysis_summary = analyzer.get_analysis_summary()
    print(f"Total sequences analyzed: {analysis_summary['total_sequences']}")
    print(f"Total estimated savings: {analysis_summary['total_savings_seconds']}s")
    print(f"Average savings per sequence: {analysis_summary['average_savings_seconds']:.0f}s")
    
    print("\n" + "=" * 60)
    print("Analysis complete. Results can be exported to manufacturing execution system.")
    print("=" * 60)


if __name__ == "__main__":
    main()
