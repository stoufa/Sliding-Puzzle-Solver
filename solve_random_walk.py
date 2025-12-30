#!/usr/bin/env python3
"""
Random Walk Solver for Sliding Puzzle

This is the simplest possible approach - just make random moves
until we accidentally solve the puzzle. This serves as a baseline
to show how much better informed search algorithms are.

Expected performance: Terrible! Only works for very easy puzzles.
"""

import sys
import random
import time
from typing import List, Tuple, Optional


class RandomWalkSolver:
    def __init__(self, board: List[List[str]]):
        self.initial_board = [row[:] for row in board]
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        self.moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        self.move_names = list(self.moves_map.keys())

        # Precompute goal state
        self.goal_board = self.create_goal_board()

        # Statistics
        self.attempts = 0

    def create_goal_board(self) -> List[List[str]]:
        """Create the goal board state"""
        goal = []
        num = 1
        for i in range(self.rows):
            row = []
            for j in range(self.cols):
                if i == self.rows - 1 and j == self.cols - 1:
                    row.append('.')
                else:
                    row.append(str(num))
                    num += 1
            goal.append(row)
        return goal

    def find_empty(self, board: List[List[str]]) -> Tuple[int, int]:
        """Find the position of the empty tile"""
        for i in range(self.rows):
            for j in range(self.cols):
                if board[i][j] == '.':
                    return (i, j)
        return (0, 0)

    def apply_move(self, board: List[List[str]], move: str) -> Optional[List[List[str]]]:
        """Apply a single move to the board"""
        if move not in self.moves_map:
            return None

        empty_pos = self.find_empty(board)
        dy, dx = self.moves_map[move]
        new_y, new_x = empty_pos[0] + dy, empty_pos[1] + dx

        # Check bounds
        if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
            return None

        # Make move
        new_board = [row[:] for row in board]
        new_board[empty_pos[0]][empty_pos[1]] = new_board[new_y][new_x]
        new_board[new_y][new_x] = '.'

        return new_board

    def is_solved(self, board: List[List[str]]) -> bool:
        """Check if the puzzle is solved"""
        return board == self.goal_board

    def get_valid_moves(self, board: List[List[str]]) -> List[str]:
        """Get all valid moves from current position"""
        valid = []
        for move in self.move_names:
            if self.apply_move(board, move) is not None:
                valid.append(move)
        return valid

    def random_walk(self, max_moves: int) -> Optional[List[str]]:
        """
        Perform a random walk - just make random moves

        Args:
            max_moves: Maximum number of moves to try

        Returns:
            List of moves if solution found, None otherwise
        """
        board = [row[:] for row in self.initial_board]
        moves = []
        last_move = None

        for step in range(max_moves):
            if self.is_solved(board):
                return moves

            # Get valid moves
            valid_moves = self.get_valid_moves(board)

            # Filter out the reverse of the last move to avoid immediate backtracking
            if last_move:
                reverse = {'U': 'D', 'D': 'U', 'L': 'R', 'R': 'L'}
                if reverse[last_move] in valid_moves and len(valid_moves) > 1:
                    valid_moves = [m for m in valid_moves if m != reverse[last_move]]

            # Choose random move
            move = random.choice(valid_moves)
            board = self.apply_move(board, move)
            moves.append(move)
            last_move = move

        return None

    def solve(self, max_moves: int = 1000, max_attempts: int = 100,
             timeout: int = 60) -> Optional[List[str]]:
        """
        Try random walks until solution found or timeout

        Args:
            max_moves: Maximum moves per attempt
            max_attempts: Maximum number of attempts
            timeout: Maximum time in seconds
        """
        start_time = time.time()

        print(f"Random Walk Solver")
        print(f"Max moves per attempt: {max_moves}")
        print(f"Max attempts: {max_attempts}")
        print("-" * 70)

        for attempt in range(max_attempts):
            if time.time() - start_time > timeout:
                print(f"\nTimeout reached ({timeout}s)")
                break

            self.attempts += 1

            if attempt % 10 == 0:
                elapsed = time.time() - start_time
                print(f"Attempt {attempt + 1}/{max_attempts}, Time: {elapsed:.1f}s")

            solution = self.random_walk(max_moves)

            if solution:
                elapsed = time.time() - start_time
                print(f"\n✓ Solution found on attempt {attempt + 1}!")
                print(f"  Time: {elapsed:.2f}s")
                print(f"  Moves: {len(solution)}")
                return solution

        print(f"\nNo solution found after {self.attempts} attempts")
        return None


def read_puzzle(filename: str) -> List[List[str]]:
    """Read puzzle from file"""
    board = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                row = line.replace('\t', ' ').split()
                if row:
                    board.append(row)
    return board


def print_board(board: List[List[str]]):
    """Pretty print the board"""
    for row in board:
        print(' '.join(f"{tile:>2}" for tile in row))


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 solve_random_walk.py <puzzle_file> [options]")
        print("\nOptions:")
        print("  --max-moves <n>     Max moves per attempt (default: 1000)")
        print("  --max-attempts <n>  Max attempts (default: 100)")
        print("  --timeout <s>       Timeout in seconds (default: 60)")
        sys.exit(1)

    puzzle_file = sys.argv[1]

    # Parse options
    max_moves = 1000
    max_attempts = 100
    timeout = 60

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--max-moves' and i + 1 < len(sys.argv):
            max_moves = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--max-attempts' and i + 1 < len(sys.argv):
            max_attempts = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--timeout' and i + 1 < len(sys.argv):
            timeout = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1

    # Read puzzle
    board = read_puzzle(puzzle_file)

    print("Initial board:")
    print_board(board)
    print()

    # Solve
    solver = RandomWalkSolver(board)
    solution = solver.solve(max_moves, max_attempts, timeout)

    if solution:
        print("\n" + "=" * 70)
        print("SOLUTION FOUND!")
        print("=" * 70)
        print(f"Attempts: {solver.attempts}")
        print(f"Moves: {len(solution)}")
        print(f"Solution: {' '.join(solution)}")

        # Verify
        board_copy = [row[:] for row in board]
        for move in solution:
            board_copy = solver.apply_move(board_copy, move)

        print("\nFinal board:")
        print_board(board_copy)

        if solver.is_solved(board_copy):
            print("\n✓ Solution verified!")
        else:
            print("\n✗ Solution verification failed!")
    else:
        print("\n" + "=" * 70)
        print("NO SOLUTION FOUND")
        print("=" * 70)
        print(f"Tried {solver.attempts} random walk attempts")
        print("Random walk is extremely inefficient - try a smarter algorithm!")


if __name__ == "__main__":
    main()

