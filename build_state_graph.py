#!/usr/bin/env python3
"""
Build Complete State Graph for Sliding Puzzles

Pre-computes ALL possible board states and their transitions from the solved state.
This creates a graph where:
- Nodes = board states
- Edges = valid moves between states

For an n×n puzzle: (n² - 1)! / 2 reachable states
Examples:
- 3×3: 9!/2 = 181,440 states
- 4×4: 16!/2 = 10,461,394,944,000 states (too large!)

The graph is saved to disk for instant lookups later.
"""

import sys
import pickle
import gzip
import time
import os
from collections import deque
from typing import Tuple, Dict, List, Set, Optional


class StateGraphBuilder:
    def __init__(self, rows: int, cols: int):
        self.rows = rows
        self.cols = cols
        self.size = rows * cols

        # Graph structure: state -> {neighbor_state: move, ...}
        self.graph: Dict[str, Dict[str, str]] = {}

        # Distance from solved state: state -> distance
        self.distances: Dict[str, int] = {}

        # Move directions
        self.moves = {
            'U': (-1, 0),
            'D': (1, 0),
            'L': (0, -1),
            'R': (0, 1)
        }

        # Statistics
        self.states_explored = 0
        self.start_time = None

    def create_solved_state(self) -> Tuple[Tuple[str, ...], Tuple[int, int]]:
        """Create the solved state configuration"""
        state = []
        num = 1
        for i in range(self.rows):
            for j in range(self.cols):
                if i == self.rows - 1 and j == self.cols - 1:
                    state.append('.')
                else:
                    state.append(str(num))
                    num += 1

        empty_pos = (self.rows - 1, self.cols - 1)
        return tuple(state), empty_pos

    def state_to_string(self, state: Tuple[str, ...]) -> str:
        """Convert state tuple to string for hashing"""
        return '|'.join(state)

    def string_to_state(self, state_str: str) -> Tuple[str, ...]:
        """Convert string back to state tuple"""
        return tuple(state_str.split('|'))

    def get_empty_pos(self, state: Tuple[str, ...]) -> Tuple[int, int]:
        """Find position of empty tile"""
        idx = state.index('.')
        return (idx // self.cols, idx % self.cols)

    def apply_move(self, state: Tuple[str, ...], empty_pos: Tuple[int, int],
                   move: str) -> Optional[Tuple[Tuple[str, ...], Tuple[int, int]]]:
        """Apply a move to a state, return new state and empty position"""
        dy, dx = self.moves[move]
        new_y, new_x = empty_pos[0] + dy, empty_pos[1] + dx

        # Check bounds
        if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
            return None

        # Make move
        state_list = list(state)
        empty_idx = empty_pos[0] * self.cols + empty_pos[1]
        new_idx = new_y * self.cols + new_x

        state_list[empty_idx], state_list[new_idx] = state_list[new_idx], state_list[empty_idx]

        return tuple(state_list), (new_y, new_x)

    def estimate_total_states(self) -> int:
        """Estimate number of reachable states"""
        import math

        total = math.factorial(self.size)

        # For square boards, divide by 2 (parity)
        if self.rows == self.cols:
            total //= 2

        return total

    def build_graph(self, max_states: Optional[int] = None,
                   progress_interval: int = 10000) -> bool:
        """
        Build the complete state graph using BFS from solved state

        Args:
            max_states: Maximum number of states to explore (safety limit)
            progress_interval: Print progress every N states

        Returns:
            True if completed, False if stopped early
        """
        self.start_time = time.time()

        # Estimate total states
        estimated = self.estimate_total_states()

        print(f"Building state graph for {self.rows}×{self.cols} puzzle")
        print(f"Estimated reachable states: {estimated:,}")

        if max_states:
            print(f"Safety limit: {max_states:,} states")

        if estimated > 1_000_000_000:
            print("\n⚠️  WARNING: This will require HUGE memory and time!")
            print("   Consider using a smaller board size.")
            response = input("\nContinue? (yes/no): ")
            if response.lower() != 'yes':
                return False

        print("\nStarting BFS exploration from solved state...")
        print("-" * 70)

        # Initialize with solved state
        solved_state, solved_empty = self.create_solved_state()
        solved_str = self.state_to_string(solved_state)

        self.graph[solved_str] = {}
        self.distances[solved_str] = 0

        # BFS queue: (state_str, empty_pos, distance)
        queue = deque([(solved_str, solved_empty, 0)])
        visited = {solved_str}

        max_distance = 0

        while queue:
            current_str, empty_pos, distance = queue.popleft()
            current_state = self.string_to_state(current_str)

            # Progress reporting
            self.states_explored += 1
            if self.states_explored % progress_interval == 0:
                elapsed = time.time() - self.start_time
                rate = self.states_explored / elapsed if elapsed > 0 else 0
                pct = (self.states_explored / estimated * 100) if estimated > 0 else 0

                print(f"States: {self.states_explored:,} ({pct:.2f}%) | "
                      f"Max distance: {max_distance} | "
                      f"Rate: {rate:.0f} states/s | "
                      f"Time: {elapsed:.1f}s")

            # Check limit
            if max_states and self.states_explored >= max_states:
                print(f"\n⚠️  Reached safety limit of {max_states:,} states")
                return False

            # Explore all possible moves
            for move in self.moves:
                result = self.apply_move(current_state, empty_pos, move)

                if result:
                    new_state, new_empty = result
                    new_str = self.state_to_string(new_state)

                    # Add edge
                    if new_str not in self.graph[current_str]:
                        self.graph[current_str][new_str] = move

                    # If not visited, add to queue
                    if new_str not in visited:
                        visited.add(new_str)
                        new_distance = distance + 1

                        self.graph[new_str] = {}
                        self.distances[new_str] = new_distance
                        queue.append((new_str, new_empty, new_distance))

                        max_distance = max(max_distance, new_distance)

        elapsed = time.time() - self.start_time

        print("\n" + "=" * 70)
        print("GRAPH BUILD COMPLETE!")
        print("=" * 70)
        print(f"Total states explored: {self.states_explored:,}")
        print(f"Maximum distance from solved: {max_distance} moves")
        print(f"Time taken: {elapsed:.2f} seconds")
        print(f"Average rate: {self.states_explored / elapsed:.0f} states/second")

        return True

    def save_graph(self, filename: Optional[str] = None) -> str:
        """Save graph to compressed file"""
        if not filename:
            filename = f"state_graph_{self.rows}x{self.cols}.pkl.gz"

        print(f"\nSaving graph to {filename}...")

        data = {
            'rows': self.rows,
            'cols': self.cols,
            'graph': self.graph,
            'distances': self.distances,
            'states_count': len(self.graph),
            'build_time': time.time() - self.start_time if self.start_time else 0
        }

        with gzip.open(filename, 'wb') as f:
            pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

        file_size = os.path.getsize(filename)
        print(f"✓ Saved successfully!")
        print(f"  File size: {file_size / 1024 / 1024:.2f} MB")
        print(f"  States: {len(self.graph):,}")

        return filename

    def print_statistics(self):
        """Print graph statistics"""
        if not self.graph:
            print("Graph is empty")
            return

        print("\n" + "=" * 70)
        print("GRAPH STATISTICS")
        print("=" * 70)

        # Distance distribution
        dist_counts = {}
        for dist in self.distances.values():
            dist_counts[dist] = dist_counts.get(dist, 0) + 1

        print(f"\nBoard size: {self.rows}×{self.cols}")
        print(f"Total states: {len(self.graph):,}")
        print(f"Total edges: {sum(len(neighbors) for neighbors in self.graph.values()):,}")
        print(f"\nDistance distribution from solved state:")

        for dist in sorted(dist_counts.keys()):
            count = dist_counts[dist]
            pct = count / len(self.graph) * 100
            bar = '█' * int(pct / 2)
            print(f"  {dist:2d} moves: {count:8,} states ({pct:5.2f}%) {bar}")

        max_dist = max(self.distances.values()) if self.distances else 0
        print(f"\nMaximum distance (God's number): {max_dist} moves")


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 build_state_graph.py <rows> [cols] [options]")
        print("\nExamples:")
        print("  python3 build_state_graph.py 3          # 3×3 puzzle")
        print("  python3 build_state_graph.py 3 3        # 3×3 puzzle")
        print("  python3 build_state_graph.py 2 4        # 2×4 puzzle")
        print("\nOptions:")
        print("  --max-states <n>   Safety limit on number of states")
        print("  --output <file>    Output filename")
        print("\nEstimated states:")
        print("  2×2: 12 states")
        print("  2×3: 360 states")
        print("  3×3: 181,440 states (~5 MB)")
        print("  2×4: 20,160 states")
        print("  3×4: 239,500,800 states (~10 GB) - NOT RECOMMENDED")
        print("  4×4: 10,461,394,944,000 states - IMPOSSIBLE")
        sys.exit(1)

    # Parse arguments
    rows = int(sys.argv[1])
    cols = int(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].isdigit() else rows

    max_states = None
    output_file = None

    i = 2 if cols != rows else 1
    while i < len(sys.argv):
        if sys.argv[i] == '--max-states' and i + 1 < len(sys.argv):
            max_states = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--output' and i + 1 < len(sys.argv):
            output_file = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # Validation
    if rows < 2 or cols < 2:
        print("Error: Board must be at least 2×2")
        sys.exit(1)

    if rows * cols > 16:
        print("Error: Board too large (max 16 tiles including empty)")
        sys.exit(1)

    # Build graph
    builder = StateGraphBuilder(rows, cols)

    success = builder.build_graph(max_states=max_states)

    if success:
        builder.print_statistics()

        # Save graph
        saved_file = builder.save_graph(output_file)

        print(f"\n✓ Graph ready for use!")
        print(f"\nTo solve puzzles using this graph:")
        print(f"  python3 solve_with_graph.py {saved_file} <puzzle_file>")
    else:
        print("\n⚠️  Graph build incomplete (stopped early)")


if __name__ == "__main__":
    main()

