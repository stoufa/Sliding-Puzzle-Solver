import os
import sys
import time
from flask import Flask, render_template, request, jsonify, send_from_directory
from typing import List, Tuple, Set, Optional, Dict
import heapq

# Make sure repository root is on path
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

app = Flask(__name__)
app.secret_key = 'constrained-solver-webapp-2025'


class ConstrainedPieceSolver:
    """Constrained piece movement solver for webapp"""

    def __init__(self, board: List[List[str]]):
        self.initial_board = board
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        self.moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        self.move_names = list(self.moves_map.keys())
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

        if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
            return None

        new_board = [row[:] for row in board]
        new_board[empty_pos[0]][empty_pos[1]] = new_board[new_y][new_x]
        new_board[new_y][new_x] = '.'
        return new_board

    def get_valid_moves(self, board: List[List[str]], frozen_pieces: Set[str]) -> List[Tuple[str, List[List[str]]]]:
        """Get all valid moves that don't move frozen pieces"""
        valid = []
        empty_pos = self.find_empty_position(board)

        for move_name, (dy, dx) in self.moves_map.items():
            new_y, new_x = empty_pos[0] + dy, empty_pos[1] + dx

            if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
                continue

            piece_to_move = board[new_y][new_x]
            if piece_to_move in frozen_pieces or piece_to_move == '.':
                continue

            new_board = self.apply_move(board, move_name)
            if new_board:
                valid.append((move_name, new_board))

        return valid

    def manhattan_distance(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> int:
        """Calculate Manhattan distance between two positions"""
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])

    def heuristic(self, board: List[List[str]], target_piece: str, target_pos: Tuple[int, int]) -> int:
        """Heuristic: Manhattan distance from piece to target position"""
        current_pos = self.find_piece_position(board, target_piece)
        if not current_pos:
            return 9999
        return self.manhattan_distance(current_pos, target_pos)

    def solve_astar(self, target_piece: str, target_pos: Tuple[int, int],
                   frozen_pieces: Set[str], max_moves: int = 100) -> Optional[Dict]:
        """Solve using A* and return solution with all states"""
        initial_pos = self.find_piece_position(self.initial_board, target_piece)
        if initial_pos == target_pos:
            return {'moves': [], 'states': [self.initial_board], 'stats': {
                'states_explored': 0, 'max_queue_size': 0
            }}

        initial_tuple = self.board_to_tuple(self.initial_board)
        initial_h = self.heuristic(self.initial_board, target_piece, target_pos)

        heap = [(initial_h, 0, initial_tuple, [])]
        visited = {initial_tuple: 0}

        self.states_explored = 0
        self.max_queue_size = 1

        while heap:
            f_score, g_score, board_tuple, path = heapq.heappop(heap)

            board = self.tuple_to_board(board_tuple)
            current_pos = self.find_piece_position(board, target_piece)

            if current_pos == target_pos:
                # Reconstruct all board states
                states = [self.initial_board]
                temp_board = [row[:] for row in self.initial_board]
                for move in path:
                    temp_board = self.apply_move(temp_board, move)
                    states.append([row[:] for row in temp_board])

                return {
                    'moves': path,
                    'states': states,
                    'stats': {
                        'states_explored': self.states_explored,
                        'max_queue_size': self.max_queue_size
                    }
                }

            if len(path) >= max_moves:
                continue

            self.states_explored += 1

            for move_name, new_board in self.get_valid_moves(board, frozen_pieces):
                new_tuple = self.board_to_tuple(new_board)
                new_g = g_score + 1

                if new_tuple not in visited or new_g < visited[new_tuple]:
                    visited[new_tuple] = new_g
                    new_h = self.heuristic(new_board, target_piece, target_pos)
                    new_f = new_g + new_h

                    heapq.heappush(heap, (new_f, new_g, new_tuple, path + [move_name]))
                    self.max_queue_size = max(self.max_queue_size, len(heap))

        return None


class BoardToBoardSolver:
    """Solve from any start board to any target board with wildcard support"""

    def __init__(self, start_board: List[List[str]], target_board: List[List[str]]):
        self.start_board = start_board
        self.target_board = target_board
        self.rows = len(start_board)
        self.cols = len(start_board[0]) if start_board else 0
        self.moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        self.states_explored = 0
        self.max_queue_size = 0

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

        if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
            return None

        new_board = [row[:] for row in board]
        new_board[empty_pos[0]][empty_pos[1]] = new_board[new_y][new_x]
        new_board[new_y][new_x] = '.'
        return new_board

    def matches_target(self, board: List[List[str]]) -> bool:
        """Check if board matches target (wildcards '*' match anything, no '.' means empty position is wildcard)"""
        target_has_empty = any(cell == '.' for row in self.target_board for cell in row)

        for i in range(self.rows):
            for j in range(self.cols):
                target_cell = self.target_board[i][j]
                board_cell = board[i][j]

                # Wildcard matches anything (including empty)
                if target_cell == '*':
                    continue

                # Target specifies empty here
                if target_cell == '.':
                    if board_cell != '.':
                        return False
                    continue

                # Target specifies a specific piece (not wildcard, not empty)
                # Board must have that exact piece at this position
                if board_cell != target_cell:
                    # If board has empty here but target expects a piece, it's a mismatch
                    # (Unless target doesn't specify empty anywhere, then we need to allow
                    # empty to be elsewhere, but this specific position must have the piece)
                    return False

        return True

    def count_mismatches(self, board: List[List[str]]) -> int:
        """Count how many cells don't match target (ignoring wildcards and empty if not specified)"""
        count = 0
        target_has_empty = any(cell == '.' for row in self.target_board for cell in row)

        for i in range(self.rows):
            for j in range(self.cols):
                target_cell = self.target_board[i][j]
                board_cell = board[i][j]

                # Skip wildcards
                if target_cell == '*':
                    continue

                # Skip empty cell if target doesn't specify it
                if board_cell == '.' and not target_has_empty:
                    continue

                # Count mismatch
                if board_cell != target_cell:
                    count += 1

        return count

    def solve_astar(self, max_moves: int = 100) -> Optional[Dict]:
        """Solve using A* to reach target board"""
        if self.matches_target(self.start_board):
            return {'moves': [], 'states': [self.start_board], 'stats': {
                'states_explored': 0, 'max_queue_size': 0
            }}

        initial_tuple = self.board_to_tuple(self.start_board)
        initial_h = self.count_mismatches(self.start_board)

        heap = [(initial_h, 0, initial_tuple, [])]
        visited = {initial_tuple: 0}

        self.states_explored = 0
        self.max_queue_size = 1

        while heap:
            f_score, g_score, board_tuple, path = heapq.heappop(heap)

            board = self.tuple_to_board(board_tuple)

            if self.matches_target(board):
                # Reconstruct all board states
                states = [self.start_board]
                temp_board = [row[:] for row in self.start_board]
                for move in path:
                    temp_board = self.apply_move(temp_board, move)
                    states.append([row[:] for row in temp_board])

                return {
                    'moves': path,
                    'states': states,
                    'stats': {
                        'states_explored': self.states_explored,
                        'max_queue_size': self.max_queue_size
                    }
                }

            if len(path) >= max_moves:
                continue

            self.states_explored += 1

            # Try all moves
            for move_name, (dy, dx) in self.moves_map.items():
                new_board = self.apply_move(board, move_name)

                if new_board:
                    new_tuple = self.board_to_tuple(new_board)
                    new_g = g_score + 1

                    if new_tuple not in visited or new_g < visited[new_tuple]:
                        visited[new_tuple] = new_g
                        new_h = self.count_mismatches(new_board)
                        new_f = new_g + new_h

                        heapq.heappush(heap, (new_f, new_g, new_tuple, path + [move_name]))
                        self.max_queue_size = max(self.max_queue_size, len(heap))

        return None


def is_solvable(board: List[List[str]]) -> bool:
    """Check if the puzzle is solvable using parity"""
    rows = len(board)
    cols = len(board[0]) if board else 0

    # Flatten board
    flat = []
    empty_row = 0

    for i, row in enumerate(board):
        for j, val in enumerate(row):
            if val == '.':
                empty_row = i
            else:
                try:
                    flat.append(int(val))
                except ValueError:
                    # Non-numeric pieces - can't determine solvability easily
                    return True  # Assume solvable

    # Count inversions
    inversions = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] > flat[j]:
                inversions += 1

    # For square boards
    if rows == cols:
        if rows % 2 == 1:
            # Odd width: inversions must be even
            return inversions % 2 == 0
        else:
            # Even width: inversions + empty row (from bottom) must be odd
            empty_from_bottom = rows - empty_row
            return (inversions + empty_from_bottom) % 2 == 1
    else:
        # Non-square: check inversions parity
        return inversions % 2 == 0


def validate_board(board: List[List[str]]) -> Dict:
    """Validate board structure and properties"""
    if not board or not board[0]:
        return {'valid': False, 'error': 'Empty board'}

    rows = len(board)
    cols = len(board[0])

    # Check minimum size
    if rows < 2 or cols < 2:
        return {'valid': False, 'error': 'Board must be at least 2×2'}

    # Check rectangular
    for i, row in enumerate(board):
        if len(row) != cols:
            return {'valid': False, 'error': f'Row {i} has inconsistent width'}

    # Count empty cells
    empty_count = 0
    pieces = []
    for row in board:
        for cell in row:
            if cell == '.':
                empty_count += 1
            else:
                if cell in pieces:
                    return {'valid': False, 'error': f'Duplicate piece: {cell}'}
                pieces.append(cell)

    if empty_count != 1:
        return {'valid': False, 'error': f'Must have exactly 1 empty cell, found {empty_count}'}

    # Check solvability
    if not is_solvable(board):
        return {'valid': False, 'error': 'Puzzle is not solvable (parity check failed)'}

    return {'valid': True, 'rows': rows, 'cols': cols, 'pieces': len(pieces)}


@app.route('/')
def index():
    """Main page with mode selection"""
    return render_template('index_multi.html')


@app.route('/mode/constrained')
def mode_constrained():
    """Constrained piece solver mode"""
    return render_template('constrained_index.html')


@app.route('/mode/board-to-board')
def mode_board_to_board():
    """Board to board solver mode"""
    return render_template('board_to_board.html')


@app.route('/api/solve_board_to_board', methods=['POST'])
def solve_board_to_board():
    """API endpoint to solve from start board to target board"""
    try:
        data = request.get_json()
        start_board = data.get('start_board')
        target_board = data.get('target_board')
        max_moves = data.get('max_moves', 100)

        if not start_board or not target_board:
            return jsonify({'error': 'Missing required parameters'}), 400

        # Validate boards have same dimensions
        if len(start_board) != len(target_board):
            return jsonify({'error': 'Start and target boards must have same dimensions'}), 400

        if len(start_board[0]) != len(target_board[0]):
            return jsonify({'error': 'Start and target boards must have same dimensions'}), 400

        # Validate start board
        validation = validate_board(start_board)
        if not validation['valid']:
            return jsonify({'error': f"Invalid start board: {validation['error']}"}), 400

        # Count wildcards in target
        wildcard_count = sum(1 for row in target_board for cell in row if cell == '*')
        empty_count = sum(1 for row in target_board for cell in row if cell == '.')

        # Target board validation
        total_cells = len(target_board) * len(target_board[0])

        # Can have 0 or 1 empty cell in target (0 means we don't care where it is)
        if empty_count > 1:
            return jsonify({'error': 'Target board can have at most 1 empty cell'}), 400

        # Must have at least one non-wildcard cell (excluding empty)
        non_wildcard_non_empty = total_cells - wildcard_count - empty_count
        if non_wildcard_non_empty == 0:
            return jsonify({'error': 'Target board must have at least one non-wildcard, non-empty cell'}), 400

        solver = BoardToBoardSolver(start_board, target_board)
        start_time = time.time()

        result = solver.solve_astar(max_moves)

        elapsed = time.time() - start_time

        if result:
            return jsonify({
                'success': True,
                'moves': result['moves'],
                'states': result['states'],
                'time': elapsed,
                'stats': result['stats']
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No solution found within move limit'
            })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/validate_board', methods=['POST'])
def validate_board_api():
    """API endpoint to validate a board"""
    try:
        data = request.get_json()
        board = data.get('board')

        if not board:
            return jsonify({'valid': False, 'error': 'No board provided'}), 400

        result = validate_board(board)
        return jsonify(result)

    except Exception as e:
        return jsonify({'valid': False, 'error': str(e)}), 500


@app.route('/api/solve_constrained', methods=['POST'])
def solve_constrained():
    """API endpoint to solve constrained piece movement"""
    try:
        data = request.get_json()
        board = data.get('board')
        target_piece = data.get('target_piece')
        target_row = data.get('target_row')
        target_col = data.get('target_col')
        frozen_pieces = set(data.get('frozen_pieces', []))
        max_moves = data.get('max_moves', 100)

        if not board or not target_piece or target_row is None or target_col is None:
            return jsonify({'error': 'Missing required parameters'}), 400

        # Validate board first
        validation = validate_board(board)
        if not validation['valid']:
            return jsonify({'error': f"Invalid board: {validation['error']}"}), 400

        # Check if target position is valid
        if target_row < 0 or target_row >= len(board) or target_col < 0 or target_col >= len(board[0]):
            return jsonify({'error': 'Target position out of bounds'}), 400

        solver = ConstrainedPieceSolver(board)
        start_time = time.time()

        result = solver.solve_astar(target_piece, (target_row, target_col), frozen_pieces, max_moves)

        elapsed = time.time() - start_time

        if result:
            return jsonify({
                'success': True,
                'moves': result['moves'],
                'states': result['states'],
                'time': elapsed,
                'stats': result['stats']
            })
        else:
            return jsonify({
                'success': False,
                'error': 'No solution found within move limit'
            })

    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/static/<path:path>')
def send_static(path):
    return send_from_directory('static', path)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

