import sys
from typing import List, Tuple, Optional

class SlidingPuzzle:
    # Precompute goal positions for better performance
    goal_positions = {}
    
    def __init__(self, board: List[List[str]], empty_pos: Optional[Tuple[int, int]] = None):
        self.board = board
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        
        if empty_pos is None:
            self.empty_pos = self._find_empty()
        else:
            self.empty_pos = empty_pos
        
        # Initialize goal positions once
        if not SlidingPuzzle.goal_positions:
            self._init_goal_positions()
    
    def _find_empty(self) -> Tuple[int, int]:
        """Find the position of the empty tile"""
        for i in range(self.rows):
            for j in range(self.cols):
                if self.board[i][j] == '.':
                    return (i, j)
        raise ValueError("No empty tile found in puzzle")
    
    def _init_goal_positions(self):
        """Precompute goal positions for all tiles"""
        SlidingPuzzle.goal_positions['.'] = (self.rows - 1, self.cols - 1)
        num = 1
        for i in range(self.rows):
            for j in range(self.cols):
                if i == self.rows - 1 and j == self.cols - 1:
                    break
                SlidingPuzzle.goal_positions[str(num)] = (i, j)
                num += 1
    
    def linear_conflict(self) -> int:
        """
        Enhanced heuristic: Manhattan distance + Linear Conflict
        Linear conflict adds 2 to heuristic for each pair of tiles in their goal row/column
        but in wrong order relative to each other
        """
        md = 0
        lc = 0
        
        # Calculate Manhattan distance and check for linear conflicts
        for i in range(self.rows):
            for j in range(self.cols):
                tile = self.board[i][j]
                if tile != '.':
                    goal_i, goal_j = SlidingPuzzle.goal_positions[tile]
                    md += abs(i - goal_i) + abs(j - goal_j)
                    
                    # Check for linear conflicts in rows
                    if i == goal_i:
                        for k in range(j + 1, self.cols):
                            tile2 = self.board[i][k]
                            if tile2 != '.':
                                goal_i2, goal_j2 = SlidingPuzzle.goal_positions[tile2]
                                if goal_i2 == i and goal_j2 < goal_j:
                                    lc += 2
                    
                    # Check for linear conflicts in columns
                    if j == goal_j:
                        for k in range(i + 1, self.rows):
                            tile2 = self.board[k][j]
                            if tile2 != '.':
                                goal_i2, goal_j2 = SlidingPuzzle.goal_positions[tile2]
                                if goal_j2 == j and goal_i2 < goal_i:
                                    lc += 2
        
        return md + lc
    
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
        """Move empty tile in given direction"""
        i, j = self.empty_pos
        di, dj = direction
        ni, nj = i + di, j + dj
        
        if 0 <= ni < self.rows and 0 <= nj < self.cols:
            # Create new board efficiently
            new_board = [row[:] for row in self.board]
            new_board[i][j], new_board[ni][nj] = new_board[ni][nj], new_board[i][j]
            return SlidingPuzzle(new_board, (ni, nj))
        return None
    
    def to_tuple(self) -> Tuple:
        """Convert board to hashable tuple"""
        return tuple(tuple(row) for row in self.board)
    
    def __str__(self) -> str:
        """String representation of the board"""
        return '\n'.join(['\t'.join(row) for row in self.board])


def ida_star(start: SlidingPuzzle) -> Optional[List[SlidingPuzzle]]:
    """Solve using IDA* with linear conflict heuristic"""
    threshold = start.linear_conflict()
    path = [start]
    nodes_explored = [0]
    
    print(f"Initial heuristic: {threshold}")
    
    iteration = 0
    while True:
        iteration += 1
        nodes_at_start = nodes_explored[0]
        result = search(path, 0, threshold, nodes_explored, set([start.to_tuple()]))
        
        if result == "FOUND":
            print(f"\nTotal nodes explored: {nodes_explored[0]}")
            return path
        if result == float('inf'):
            return None
        
        print(f"Iteration {iteration}: threshold={threshold}, nodes explored={nodes_explored[0] - nodes_at_start}")
        threshold = result


def search(path: List[SlidingPuzzle], g: int, threshold: int, 
           nodes_explored: List[int], visited: set) -> any:
    """
    Optimized depth-first search with:
    - Better heuristic (linear conflict)
    - Move ordering (prefer moves that reduce heuristic)
    - Cycle detection
    """
    node = path[-1]
    f = g + node.linear_conflict()
    nodes_explored[0] += 1
    
    if f > threshold:
        return f
    
    if node.is_goal():
        return "FOUND"
    
    min_threshold = float('inf')
    
    # Try moves in order, avoiding the reverse of last move
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
    
    # Order moves by heuristic value (best first)
    moves = []
    for direction in directions:
        neighbor = node.move(direction)
        if neighbor is not None:
            state_tuple = neighbor.to_tuple()
            if state_tuple not in visited:
                h = neighbor.linear_conflict()
                moves.append((h, direction, neighbor, state_tuple))
    
    # Sort by heuristic (best first)
    moves.sort(key=lambda x: x[0])
    
    for h, direction, neighbor, state_tuple in moves:
        visited.add(state_tuple)
        path.append(neighbor)
        
        result = search(path, g + 1, threshold, nodes_explored, visited)
        
        if result == "FOUND":
            return "FOUND"
        
        if result < min_threshold:
            min_threshold = result
        
        path.pop()
        visited.remove(state_tuple)
    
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
    
    inversions = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] > flat[j]:
                inversions += 1
    
    rows = len(board)
    cols = len(board[0])
    
    if cols % 2 == 1:
        return inversions % 2 == 0
    else:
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
    
    if not is_solvable(board):
        print("\nThis puzzle is not solvable!")
        sys.exit(1)
    
    print("\nSolving puzzle...")
    import time
    start_time = time.time()
    
    start_puzzle = SlidingPuzzle(board)
    solution = ida_star(start_puzzle)
    
    elapsed = time.time() - start_time
    
    if solution:
        print(f"\nSolution found in {len(solution) - 1} moves!")
        print(f"Time taken: {elapsed:.2f} seconds")
        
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
        print("\nNo solution found.")


if __name__ == "__main__":
    main()

