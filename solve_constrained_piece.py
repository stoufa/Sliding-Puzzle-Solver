#!/usr/bin/env python3
"""
Constrained Piece Movement Solver

Finds how to move a SPECIFIC piece from one position to another while
keeping certain pieces FROZEN (not allowed to move).

This is MUCH faster than solving the whole puzzle because:
- Smaller search space (only care about one piece)
- Fewer valid states (frozen pieces reduce options)
- Can use A* with simpler heuristic

Use cases:
- Move piece X to position Y without disturbing solved pieces
- Solve puzzle incrementally (move pieces one by one)
- Find if a specific move is possible
- Calculate movement cost for a piece
"""

import sys
from typing import List, Tuple, Set, Optional, Dict
from collections import deque
import heapq


class ConstrainedPieceSolver:
    def __init__(self, board: List[List[str]]):
        self.initial_board = board
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        self.moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        self.move_names = list(self.moves_map.keys())

        # Statistics
        self.states_explored = 0
        self.max_queue_size = 0

    def find_piece_position(self, board: List[List[str]], piece: str) -> Optional[Tuple[int, int]]:
        """Find position of a specific piece"""
        for i in range(self.rows):
            for j in range(self.cols):
                if board[i][j] == piece:
                    return (i, j)
        return None

    def find_empty_position(self, board: List[List[str]]) -> Tuple[int, int]:
        """Find position of empty tile"""
        for i in range(self.rows):
            for j in range(self.cols):
                if board[i][j] == '.':
                    return (i, j)
        return (0, 0)

    def board_to_tuple(self, board: List[List[str]]) -> Tuple[Tuple[str, ...], ...]:
        """Convert board to immutable tuple for hashing"""
        return tuple(tuple(row) for row in board)

    def tuple_to_board(self, board_tuple: Tuple[Tuple[str, ...], ...]) -> List[List[str]]:
        """Convert tuple back to board"""
        return [list(row) for row in board_tuple]

    def apply_move(self, board: List[List[str]], move: str) -> Optional[List[List[str]]]:
        """Apply a move to the board"""
        empty_pos = self.find_empty_position(board)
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

    def is_piece_frozen(self, piece: str, frozen_pieces: Set[str]) -> bool:
        """Check if a piece is frozen"""
        return piece in frozen_pieces or piece == '.'  # Empty is implicitly frozen

    def get_valid_moves(self, board: List[List[str]],
                       frozen_pieces: Set[str]) -> List[Tuple[str, List[List[str]]]]:
        """
        Get all valid moves that don't move frozen pieces

        Returns: List of (move_name, resulting_board)
        """
        valid = []
        empty_pos = self.find_empty_position(board)

        for move_name, (dy, dx) in self.moves_map.items():
            new_y, new_x = empty_pos[0] + dy, empty_pos[1] + dx

            # Check bounds
            if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
                continue

            # Check if the piece being moved is frozen
            piece_to_move = board[new_y][new_x]
            if self.is_piece_frozen(piece_to_move, frozen_pieces):
                continue

            # Valid move
            new_board = self.apply_move(board, move_name)
            if new_board:
                valid.append((move_name, new_board))

        return valid

    def manhattan_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calculate Manhattan distance between two positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def heuristic(self, board: List[List[str]], target_piece: str,
                 target_pos: Tuple[int, int]) -> int:
        """
        Heuristic: Manhattan distance from piece to target position
        """
        current_pos = self.find_piece_position(board, target_piece)
        if not current_pos:
            return 9999  # Piece not found
        return self.manhattan_distance(current_pos, target_pos)

    def solve_astar(self, target_piece: str, target_pos: Tuple[int, int],
                   frozen_pieces: Set[str], max_moves: int = 100) -> Optional[List[str]]:
        """
        Use A* to find how to move target_piece to target_pos
        while keeping frozen_pieces stationary

        Args:
            target_piece: The piece to move (e.g., '5')
            target_pos: Target position (row, col)
            frozen_pieces: Set of pieces that cannot move (e.g., {'1', '2', '3'})
            max_moves: Maximum number of moves to try

        Returns:
            List of moves if solution found, None otherwise
        """
        # Check if already at target
        initial_pos = self.find_piece_position(self.initial_board, target_piece)
        if initial_pos == target_pos:
            return []

        # Priority queue: (f_score, g_score, board_tuple, path)
        initial_tuple = self.board_to_tuple(self.initial_board)
        initial_h = self.heuristic(self.initial_board, target_piece, target_pos)

        heap = [(initial_h, 0, initial_tuple, [])]
        visited = {initial_tuple: 0}  # board -> g_score

        self.states_explored = 0
        self.max_queue_size = 1

        while heap:
            f_score, g_score, board_tuple, path = heapq.heappop(heap)

            # Check if we've reached the goal
            board = self.tuple_to_board(board_tuple)
            current_pos = self.find_piece_position(board, target_piece)

            if current_pos == target_pos:
                print(f"✓ Solution found!")
                print(f"  States explored: {self.states_explored:,}")
                print(f"  Max queue size: {self.max_queue_size:,}")
                return path

            # Check move limit
            if len(path) >= max_moves:
                continue

            # Explore neighbors
            self.states_explored += 1

            for move_name, new_board in self.get_valid_moves(board, frozen_pieces):
                new_tuple = self.board_to_tuple(new_board)
                new_g = g_score + 1

                # Check if this is a better path
                if new_tuple not in visited or new_g < visited[new_tuple]:
                    visited[new_tuple] = new_g
                    new_h = self.heuristic(new_board, target_piece, target_pos)
                    new_f = new_g + new_h

                    heapq.heappush(heap, (new_f, new_g, new_tuple, path + [move_name]))
                    self.max_queue_size = max(self.max_queue_size, len(heap))

        print(f"✗ No solution found")
        print(f"  States explored: {self.states_explored:,}")
        return None

    def solve_bfs(self, target_piece: str, target_pos: Tuple[int, int],
                 frozen_pieces: Set[str], max_moves: int = 50) -> Optional[List[str]]:
        """
        Use BFS to find shortest path (guaranteed optimal but slower)
        """
        # Check if already at target
        initial_pos = self.find_piece_position(self.initial_board, target_piece)
        if initial_pos == target_pos:
            return []

        initial_tuple = self.board_to_tuple(self.initial_board)
        queue = deque([(initial_tuple, [])])
        visited = {initial_tuple}

        self.states_explored = 0

        while queue:
            board_tuple, path = queue.popleft()

            # Check move limit
            if len(path) >= max_moves:
                continue

            self.states_explored += 1
            board = self.tuple_to_board(board_tuple)

            for move_name, new_board in self.get_valid_moves(board, frozen_pieces):
                # Check if target reached
                current_pos = self.find_piece_position(new_board, target_piece)
                if current_pos == target_pos:
                    print(f"✓ Solution found!")
                    print(f"  States explored: {self.states_explored:,}")
                    return path + [move_name]

                new_tuple = self.board_to_tuple(new_board)
                if new_tuple not in visited:
                    visited.add(new_tuple)
                    queue.append((new_tuple, path + [move_name]))

        print(f"✗ No solution found")
        print(f"  States explored: {self.states_explored:,}")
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
    """Pretty print board"""
    for row in board:
        print('  ' + ' '.join(f"{tile:>2}" for tile in row))


def visualize_solution(initial_board: List[List[str]], moves: List[str],
                      target_piece: str, target_pos: Tuple[int, int]):
    """Show step-by-step visualization"""
    solver = ConstrainedPieceSolver(initial_board)
    board = [row[:] for row in initial_board]

    print(f"\nMoving piece '{target_piece}' to position {target_pos}")
    print("\nInitial:")
    print_board(board)
    pos = solver.find_piece_position(board, target_piece)
    print(f"  '{target_piece}' at {pos}")

    for i, move in enumerate(moves):
        board = solver.apply_move(board, move)
        if i < 10 or i == len(moves) - 1:  # Show first 10 and last
            print(f"\nStep {i+1}: {move}")
            print_board(board)
            pos = solver.find_piece_position(board, target_piece)
            print(f"  '{target_piece}' at {pos}")

    print(f"\n✓ Piece '{target_piece}' reached target {target_pos}!")


def main():
    if len(sys.argv) < 5:
        print("Usage: python3 solve_constrained_piece.py <puzzle_file> <piece> <target_row> <target_col> [frozen_pieces...]")
        print("\nExample:")
        print("  python3 solve_constrained_piece.py puzzle.txt 5 0 1 1 2 3")
        print("  # Move piece '5' to position (0,1) while keeping pieces 1,2,3 frozen")
        print("\nOptions:")
        print("  --algorithm <bfs|astar>  Choose algorithm (default: astar)")
        print("  --max-moves <n>          Maximum moves to try (default: 100)")
        print("  --visualize              Show step-by-step solution")
        sys.exit(1)

    puzzle_file = sys.argv[1]
    target_piece = sys.argv[2]
    target_row = int(sys.argv[3])
    target_col = int(sys.argv[4])

    # Parse frozen pieces and options
    frozen_pieces = set()
    algorithm = 'astar'
    max_moves = 100
    visualize = False

    i = 5
    while i < len(sys.argv):
        if sys.argv[i] == '--algorithm' and i + 1 < len(sys.argv):
            algorithm = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == '--max-moves' and i + 1 < len(sys.argv):
            max_moves = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--visualize':
            visualize = True
            i += 1
        else:
            # Treat as frozen piece
            frozen_pieces.add(sys.argv[i])
            i += 1

    # Read puzzle
    board = read_puzzle(puzzle_file)

    print("=" * 70)
    print("CONSTRAINED PIECE MOVEMENT SOLVER")
    print("=" * 70)
    print(f"\nInitial board:")
    print_board(board)

    print(f"\nTask:")
    print(f"  Move piece '{target_piece}' to position ({target_row}, {target_col})")
    print(f"  Frozen pieces: {frozen_pieces if frozen_pieces else 'none'}")
    print(f"  Algorithm: {algorithm.upper()}")
    print(f"  Max moves: {max_moves}")

    # Create solver
    solver = ConstrainedPieceSolver(board)

    # Check initial position
    initial_pos = solver.find_piece_position(board, target_piece)
    if not initial_pos:
        print(f"\n✗ Error: Piece '{target_piece}' not found on board!")
        sys.exit(1)

    print(f"\n  Current position of '{target_piece}': {initial_pos}")
    print(f"  Distance to target: {solver.manhattan_distance(initial_pos, (target_row, target_col))} (Manhattan)")

    # Solve
    print(f"\nSolving with {algorithm.upper()}...")
    print("-" * 70)

    import time
    start = time.time()

    if algorithm == 'bfs':
        solution = solver.solve_bfs(target_piece, (target_row, target_col),
                                    frozen_pieces, max_moves)
    else:
        solution = solver.solve_astar(target_piece, (target_row, target_col),
                                     frozen_pieces, max_moves)

    elapsed = time.time() - start

    print("-" * 70)
    print(f"Time: {elapsed:.3f}s")

    if solution:
        print("\n" + "=" * 70)
        print("SOLUTION")
        print("=" * 70)
        print(f"Moves: {len(solution)}")
        print(f"Solution: {' '.join(solution)}")

        if visualize:
            visualize_solution(board, solution, target_piece, (target_row, target_col))
    else:
        print("\n" + "=" * 70)
        print("NO SOLUTION FOUND")
        print("=" * 70)
        print(f"The piece cannot reach the target position with the given constraints.")
        print(f"Try:")
        print(f"  - Reducing frozen pieces")
        print(f"  - Increasing --max-moves")
        print(f"  - Different target position")


if __name__ == "__main__":
    main()

