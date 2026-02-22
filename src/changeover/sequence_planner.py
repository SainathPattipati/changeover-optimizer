"""Optimal production sequence planner for minimizing total changeover time."""

from dataclasses import dataclass
from typing import List, Dict, Tuple, Optional


@dataclass
class ProductionOrder:
    """Represents a production order in the sequence."""
    order_id: str
    product_sku: str
    quantity: int
    priority: int  # 1=highest
    due_date: str


class SequencePlanner:
    """Optimal production sequence planner.
    
    Uses nearest-neighbor heuristic with 2-opt improvement to find
    near-optimal production sequences that minimize total changeover time.
    """
    
    def __init__(self) -> None:
        """Initialize the sequence planner."""
        self.optimization_history: List[Dict] = []
    
    def plan_optimal_sequence(self, orders: List[ProductionOrder], 
                             changeover_matrix: Dict[str, Dict[str, int]]) -> List[ProductionOrder]:
        """Plan optimal production sequence considering changeover times.
        
        Args:
            orders: List of production orders to sequence
            changeover_matrix: Dictionary mapping (from_sku, to_sku) to changeover_seconds
            
        Returns:
            Ordered list of production orders with minimized changeover time
        """
        if not orders:
            return []
        
        if len(orders) == 1:
            return orders
        
        # Start with nearest-neighbor heuristic
        sequence = self._nearest_neighbor(orders, changeover_matrix)
        
        # Improve with 2-opt optimization
        improved_sequence = self._two_opt_improve(sequence, changeover_matrix)
        
        # Record optimization
        total_changeover = self._calculate_total_changeover(improved_sequence, changeover_matrix)
        self.optimization_history.append({
            "orders_count": len(orders),
            "total_changeover_seconds": total_changeover,
            "sequence": [o.product_sku for o in improved_sequence],
        })
        
        return improved_sequence
    
    def _nearest_neighbor(self, orders: List[ProductionOrder],
                         changeover_matrix: Dict[str, Dict[str, int]]) -> List[ProductionOrder]:
        """Generate initial sequence using nearest-neighbor heuristic.
        
        Args:
            orders: Production orders
            changeover_matrix: Changeover time matrix
            
        Returns:
            Initial production sequence
        """
        if not orders:
            return []
        
        # Start with highest priority order
        remaining = sorted(orders, key=lambda o: o.priority)
        sequence = [remaining[0]]
        remaining = remaining[1:]
        
        while remaining:
            last_sku = sequence[-1].product_sku
            
            # Find order with minimum changeover from last position
            best_idx = 0
            best_changeover = float('inf')
            
            for i, order in enumerate(remaining):
                changeover = changeover_matrix.get(last_sku, {}).get(order.product_sku, 300)
                if changeover < best_changeover:
                    best_changeover = changeover
                    best_idx = i
            
            sequence.append(remaining[best_idx])
            remaining.pop(best_idx)
        
        return sequence
    
    def _two_opt_improve(self, sequence: List[ProductionOrder],
                        changeover_matrix: Dict[str, Dict[str, int]]) -> List[ProductionOrder]:
        """Improve sequence using 2-opt local search.
        
        Args:
            sequence: Initial production sequence
            changeover_matrix: Changeover time matrix
            
        Returns:
            Improved production sequence
        """
        improved = True
        current_sequence = sequence.copy()
        
        while improved:
            improved = False
            current_cost = self._calculate_total_changeover(current_sequence, changeover_matrix)
            
            # Try all 2-opt swaps
            for i in range(len(current_sequence) - 1):
                for j in range(i + 2, len(current_sequence)):
                    # Create candidate solution by reversing segment
                    candidate = (
                        current_sequence[:i+1] + 
                        current_sequence[i+1:j+1][::-1] + 
                        current_sequence[j+1:]
                    )
                    
                    candidate_cost = self._calculate_total_changeover(candidate, changeover_matrix)
                    
                    if candidate_cost < current_cost:
                        current_sequence = candidate
                        current_cost = candidate_cost
                        improved = True
                        break
                
                if improved:
                    break
        
        return current_sequence
    
    def _calculate_total_changeover(self, sequence: List[ProductionOrder],
                                   changeover_matrix: Dict[str, Dict[str, int]]) -> int:
        """Calculate total changeover time for a sequence.
        
        Args:
            sequence: Production sequence
            changeover_matrix: Changeover time matrix
            
        Returns:
            Total changeover time in seconds
        """
        total = 0
        for i in range(len(sequence) - 1):
            from_sku = sequence[i].product_sku
            to_sku = sequence[i + 1].product_sku
            changeover = changeover_matrix.get(from_sku, {}).get(to_sku, 300)
            total += changeover
        return total
    
    def compare_sequences(self, sequence1: List[ProductionOrder],
                         sequence2: List[ProductionOrder],
                         changeover_matrix: Dict[str, Dict[str, int]]) -> Dict:
        """Compare two production sequences.
        
        Args:
            sequence1: First sequence
            sequence2: Second sequence
            changeover_matrix: Changeover time matrix
            
        Returns:
            Comparison dictionary with metrics
        """
        cost1 = self._calculate_total_changeover(sequence1, changeover_matrix)
        cost2 = self._calculate_total_changeover(sequence2, changeover_matrix)
        
        return {
            "sequence1_cost": cost1,
            "sequence2_cost": cost2,
            "cost_difference": cost1 - cost2,
            "better_sequence": "sequence2" if cost2 < cost1 else "sequence1",
            "improvement_percentage": abs(cost1 - cost2) / max(cost1, cost2) * 100 if max(cost1, cost2) > 0 else 0,
        }
    
    def get_optimization_summary(self) -> Dict:
        """Get summary of all optimizations performed.
        
        Returns:
            Summary statistics
        """
        if not self.optimization_history:
            return {"total_optimizations": 0}
        
        return {
            "total_optimizations": len(self.optimization_history),
            "average_changeover_seconds": sum(h["total_changeover_seconds"] for h in self.optimization_history) / len(self.optimization_history),
            "best_changeover_seconds": min(h["total_changeover_seconds"] for h in self.optimization_history),
        }
