import heapq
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
        # Tiles are numbered 1 to (rows*cols - 1), placed left-to-right, top-to-bottom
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
    
    def get_neighbors(self) -> List['SlidingPuzzle']:
        """Generate all valid moves from current state"""
        neighbors = []
        i, j = self.empty_pos
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]  # up, down, left, right
        
        for di, dj in directions:
            ni, nj = i + di, j + dj
            if 0 <= ni < self.rows and 0 <= nj < self.cols:
                # Create new board by swapping empty tile with neighbor
                new_board = [row[:] for row in self.board]
                new_board[i][j], new_board[ni][nj] = new_board[ni][nj], new_board[i][j]
                neighbors.append(SlidingPuzzle(new_board))
        
        return neighbors
    
    def to_tuple(self) -> Tuple:
        """Convert board to hashable tuple for visited set"""
        return tuple(tuple(row) for row in self.board)
    
    def __str__(self) -> str:
        """String representation of the board"""
        return '\n'.join(['\t'.join(row) for row in self.board])
    
    def __lt__(self, other):
        """For heap comparison"""
        return False


def solve_puzzle(initial_board: List[List[str]]) -> Optional[List[SlidingPuzzle]]:
    """
    Solve sliding puzzle using A* search algorithm
    Returns list of states from initial to goal, or None if unsolvable
    """
    start = SlidingPuzzle(initial_board)
    
    if start.is_goal():
        return [start]
    
    # Priority queue: (f_score, g_score, state, path)
    heap = [(start.manhattan_distance(), 0, start, [start])]
    visited = {start.to_tuple()}
    
    while heap:
        f_score, g_score, current, path = heapq.heappop(heap)
        
        if current.is_goal():
            return path
        
        # Explore neighbors
        for neighbor in current.get_neighbors():
            state_tuple = neighbor.to_tuple()
            
            if state_tuple not in visited:
                visited.add(state_tuple)
                new_g_score = g_score + 1
                new_f_score = new_g_score + neighbor.manhattan_distance()
                new_path = path + [neighbor]
                heapq.heappush(heap, (new_f_score, new_g_score, neighbor, new_path))
    
    return None  # No solution found


def parse_puzzle_file(filename: str) -> List[List[str]]:
    """Parse puzzle from a text file"""
    board = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:  # Skip empty lines
                row = line.split('\t')
                board.append(row)
    return board


def write_solution_file(solution: List[SlidingPuzzle], timestamp: str):
    """Write solution to a file in the data directory"""
    import os
    
    # Create data directory if it doesn't exist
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
    # Example: sliding_puzzle_4x4_20251017_084624.txt -> 20251017_084624
    import re
    match = re.search(r'(\d{8}_\d{6})', filename)
    if match:
        return match.group(1)
    return "unknown"


def main():
    import sys
    
    # Check if filename argument is provided
    if len(sys.argv) < 2:
        print("Error: No input file provided.")
        print("Usage: python3 solve_sliding_puzzle.py <puzzle_file>")
        print("Example: python3 solve_sliding_puzzle.py data/sliding_puzzle_4x4_20251017_084624.txt")
        sys.exit(1)
    
    # Get filename from command line argument
    filename = sys.argv[1]
    
    # Check if file exists
    import os
    if not os.path.exists(filename):
        print(f"Error: File '{filename}' not found.")
        sys.exit(1)
    
    # Parse the puzzle from file
    board = parse_puzzle_file(filename)
    
    print("Initial Board:")
    print('\n'.join(['\t'.join(row) for row in board]))
    print(f"\nBoard size: {len(board)}x{len(board[0])}")
    print("\nSolving puzzle...")
    
    # Solve the puzzle
    solution = solve_puzzle(board)
    
    if solution:
        print(f"\nSolution found in {len(solution) - 1} moves!")
        
        # Extract timestamp and write solution to file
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

