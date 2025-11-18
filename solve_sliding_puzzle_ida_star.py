import sys
from typing import List, Tuple, Optional

class SlidingPuzzle:
    def __init__(self, board: List[List[str]]):
        self.board = board
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        self.empty_pos = self._find_empty()
        
    def _find_empty(self) -> Tuple[int, int]:
        """Find the position of the empty tile (represented by '.')"""
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] == '.':
                    return (i, j)
        raise ValueError("No empty tile found in puzzle")
    
    def _get_goal_position(self, value: str) -> Tuple[int, int]:
        """Calculate where a tile should be in the solved puzzle"""
        if value == '.':
            return (self.rows - 1, self.cols - 1)
        
        num = int(value)
        num -= 1  # Convert to 0-indexed
        return (num // self.cols, num % self.cols)
    
    def manhattan_distance(self) -> int:
        """Calculate Manhattan distance heuristic"""
        distance = 0
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] != '.':
                    goal_i, goal_j = self._get_goal_position(self.board[i][j])
                    distance += abs(i - goal_i) + abs(j - goal_j)
        return distance
    
    def is_goal(self) -> bool:
        """Check if puzzle is solved"""
        expected = 1
        for i in range(self.rows):
            for j in range(self.cols):
                if i == self.rows - 1 and j == self.cols - 1:
                    return self.board[i][j] == '.'
                if self.board[i][j] != str(expected):
                    return False
                expected += 1
        return True
    
    def move(self, direction: Tuple[int, int]) -> Optional['SlidingPuzzle']:
        """Move empty tile in given direction, return new state or None if invalid"""
        i, j = self.empty_pos
        di, dj = direction
        ni, nj = i + di, j + dj
        
        if 0 <= ni < self.rows and 0 <= nj < self.cols:
            new_board = [row[:] for row in self.board]
            new_board[i][j], new_board[ni][nj] = new_board[ni][nj], new_board[i][j]
            return SlidingPuzzle(new_board)
        return None
    
    def to_tuple(self) -> Tuple:
        """Convert board to hashable tuple"""
        return tuple(tuple(row) for row in self.board)
    
    def __str__(self) -> str:
        """String representation of the board"""
        return '\n'.join(['\t'.join(row) for row in self.board])


def ida_star(start: SlidingPuzzle) -> Optional[List[SlidingPuzzle]]:
    """
    Solve using Iterative Deepening A* - much more memory efficient than A*
    """
    threshold = start.manhattan_distance()
    path = [start]
    
    while True:
        result = search(path, 0, threshold)
        if result == "FOUND":
            return path
        if result == float('inf'):
            return None  # No solution
        threshold = result
        print(f"Searching with threshold: {threshold}")


def search(path: List[SlidingPuzzle], g: int, threshold: int) -> any:
    """
    Depth-first search with f-cost threshold
    Returns: "FOUND", float('inf'), or new threshold
    """
    node = path[-1]
    f = g + node.manhattan_distance()
    
    if f > threshold:
        return f
    
    if node.is_goal():
        return "FOUND"
    
    min_threshold = float('inf')
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    
    for direction in directions:
        neighbor = node.move(direction)
        
        if neighbor is None:
            continue
        
        # Avoid cycles - don't revisit states in current path
        if any(neighbor.to_tuple() == state.to_tuple() for state in path):
            continue
        
        path.append(neighbor)
        result = search(path, g + 1, threshold)
        
        if result == "FOUND":
            return "FOUND"
        
        if result < min_threshold:
            min_threshold = result
        
        path.pop()
    
    return min_threshold


def parse_puzzle_file(filename: str) -> List[List[str]]:
    """Parse puzzle from a text file"""
    board = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                row = line.split('\t')
                board.append(row)
    return board


def write_solution_file(solution: List[SlidingPuzzle], timestamp: str):
    """Write solution to a file in the data directory"""
    import os
    
    os.makedirs('data', exist_ok=True)
    output_filename = f'data/solution_{timestamp}.txt'
    
    with open(output_filename, 'w') as f:
        for i, state in enumerate(solution):
            f.write(f"Step {i}:\n")
            f.write(str(state))
            f.write("\n\n")
    
    return output_filename


def extract_timestamp(filename: str) -> str:
    """Extract timestamp from filename"""
    import re
    match = re.search(r'(\d{8}_\d{6})', filename)
    if match:
        return match.group(1)
    return "unknown"


def is_solvable(board: List[List[str]]) -> bool:
    """Check if puzzle is solvable using inversion count"""
    flat = []
    empty_row = 0
    
    for i, row in enumerate(board):
        for j, val in enumerate(row):
            if val == '.':
                empty_row = i
            else:
                flat.append(int(val))
    
    # Count inversions
    inversions = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] > flat[j]:
                inversions += 1
    
    rows = len(board)
    cols = len(board[0])
    
    # For odd width, inversions must be even
    if cols % 2 == 1:
        return inversions % 2 == 0
    else:
        # For even width, (inversions + empty row from bottom) must be odd
        empty_row_from_bottom = rows - empty_row
        return (inversions + empty_row_from_bottom) % 2 == 1


def main():
    if len(sys.argv) < 2:
        print("Error: No input file provided.")
        print("Usage: python3 solve_sliding_puzzle.py <puzzle_file>")
        print("Example: python3 solve_sliding_puzzle.py data/sliding_puzzle_4x4_20251017_084624.txt")
        sys.exit(1)
    
    filename = sys.argv[1]
    
    import os
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    
    board = parse_puzzle_file(filename)
    
    print("Initial Board:")
    print('\n'.join(['\t'.join(row) for row in board]))
    print(f"\nBoard size: {len(board)}x{len(board[0])}")
    
    # Check if solvable
    if not is_solvable(board):
        print("\nThis puzzle is not solvable!")
        sys.exit(1)
    
    print("\nSolving puzzle using IDA* (memory-efficient)...")
    
    start = SlidingPuzzle(board)
    solution = ida_star(start)
    
    if solution:
        print(f"\nSolution found in {len(solution) - 1} moves!")
        
        timestamp = extract_timestamp(filename)
        output_file = write_solution_file(solution, timestamp)
        
        print(f"\nSolution written to: {output_file}")
        print("\nFirst few steps:")
        for i, state in enumerate(solution[:3]):
            print(f"\nStep {i}:")
            print(state)
        if len(solution) > 3:
            print(f"\n... ({len(solution) - 3} more steps in file)")
    else:
        print("\nNo solution found. The puzzle may be unsolvable.")


if __name__ == "__main__":
    main()

