#!/usr/bin/env python3
"""
Python wrapper for C++ solver
Allows easy integration into Flask web app
"""

import subprocess
import os
import tempfile
from typing import List, Optional, Tuple

class CppSolverWrapper:
    """Wrapper to call C++ solver from Python"""

    def __init__(self, cpp_executable='./solve_puzzle'):
        self.cpp_executable = cpp_executable

        # Check if executable exists
        if not os.path.exists(cpp_executable):
            raise FileNotFoundError(
                f"C++ solver not found: {cpp_executable}\n"
                "Please compile first: g++ -O3 -std=c++17 -o solve_puzzle solve_sliding_puzzle.cpp"
            )

    def solve(self, board: List[List[str]], timeout: int = 60) -> Optional[dict]:
        """
        Solve a puzzle using the C++ solver

        Args:
            board: 2D list of puzzle state (use '.' for empty)
            timeout: Maximum time in seconds

        Returns:
            dict with:
                - success: bool
                - boards: List of solution states (if successful)
                - time: float (solving time in seconds)
                - nodes: int (nodes explored)
                - moves: int (number of moves in solution)
                - error: str (if failed)
        """
        # Create temporary file for puzzle
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            puzzle_file = f.name
            for row in board:
                f.write('\t'.join(row) + '\n')

        try:
            # Run C++ solver
            result = subprocess.run(
                [self.cpp_executable, puzzle_file],
                capture_output=True,
                text=True,
                timeout=timeout
            )

            # Parse output
            output = result.stdout

            # Check if solution found
            if '✓ Solution found' not in output:
                return {
                    'success': False,
                    'error': 'No solution found or puzzle not solvable'
                }

            # Extract statistics
            time_taken = 0.0
            nodes = 0
            moves = 0

            for line in output.split('\n'):
                if 'Time taken:' in line:
                    time_str = line.split(':')[1].strip().split()[0]
                    time_taken = float(time_str)
                elif 'Total nodes explored:' in line:
                    nodes = int(line.split(':')[1].strip())
                elif 'Solution found in' in line and 'moves' in line:
                    moves = int(line.split('in')[1].split('moves')[0].strip())

            # Read solution file
            solution_file = 'data/solution_cpp.txt'
            boards = self._parse_solution_file(solution_file)

            return {
                'success': True,
                'boards': boards,
                'time': time_taken,
                'nodes': nodes,
                'moves': moves
            }

        except subprocess.TimeoutExpired:
            return {
                'success': False,
                'error': f'Solver timed out after {timeout} seconds'
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
        finally:
            # Clean up temp file
            if os.path.exists(puzzle_file):
                os.remove(puzzle_file)

    def _parse_solution_file(self, filename: str) -> List[List[List[str]]]:
        """Parse solution file and return list of board states"""
        boards = []
        current_board = []

        if not os.path.exists(filename):
            return []

        with open(filename, 'r') as f:
            for line in f:
                line = line.strip()

                if line.startswith('Step'):
                    if current_board:
                        boards.append(current_board)
                    current_board = []
                elif line and not line.startswith('Step'):
                    row = line.split('\t')
                    current_board.append(row)

        # Add last board
        if current_board:
            boards.append(current_board)

        return boards


def test_wrapper():
    """Test the wrapper"""
    print("Testing C++ Solver Wrapper...")

    # Test puzzle
    board = [
        ['8', '6', '7'],
        ['2', '5', '4'],
        ['3', '.', '1']
    ]

    wrapper = CppSolverWrapper()

    print("\nPuzzle:")
    for row in board:
        print('\t'.join(row))

    print("\nSolving...")
    result = wrapper.solve(board)

    if result['success']:
        print(f"\n✓ Solution found!")
        print(f"  Time:  {result['time']:.3f}s")
        print(f"  Nodes: {result['nodes']:,}")
        print(f"  Moves: {result['moves']}")
        print(f"  States: {len(result['boards'])}")
    else:
        print(f"\n✗ Failed: {result.get('error', 'Unknown error')}")


if __name__ == '__main__':
    test_wrapper()

