import os
import sys
import time
import json
from datetime import datetime
from flask import Flask, render_template, request, jsonify, send_from_directory
from typing import List, Tuple, Set, Optional, Dict
import heapq

# Make sure repository root is on path so we can import the solver module
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

app = Flask(__name__)
app.secret_key = 'constrained-solver-webapp-secret-2025'

# Constrained piece solver integrated into webapp
class ConstrainedPieceSolver:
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


def parse_text_to_board(text: str):
    """Parse a textarea/file text into a List[List[str]] board."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    if not lines:
        raise ValueError("No board data provided")

    board = []
    width = None
    for line in lines:
        if '\t' in line:
            row = [cell for cell in line.split('\t') if cell]
        else:
            row = line.split()
        if width is None:
            width = len(row)
        elif len(row) != width:
            raise ValueError("Inconsistent row lengths in board")
        board.append(row)

    return board


@app.route('/')
def index():
    """Main page with interactive puzzle"""
    return render_template('constrained_index.html')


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
    filename = f'solution_{timestamp}.txt'
    output_filename = os.path.join('data', filename)

    with open(output_filename, 'w') as f:
        for i, state in enumerate(boards):
            f.write(f"Step {i}:\n")
            for row in state:
                f.write('\t'.join(row) + '\n')
            f.write('\n')

    return filename


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/progress/<solve_id>')
def progress(solve_id):
    """SSE endpoint for real-time progress updates"""
    def generate():
        # Create queue for this solve session
        with progress_lock:
            if solve_id not in progress_queues:
                progress_queues[solve_id] = queue.Queue()
            progress_q = progress_queues[solve_id]

        try:
            # Send initial message
            yield f"data: {json.dumps({'message': '🔧 Initializing solver...', 'important': True})}\n\n"

            # Keep sending messages from the queue
            timeout_count = 0
            max_timeout = 1800  # 30 minutes max
            while timeout_count < max_timeout:
                try:
                    msg = progress_q.get(timeout=0.5)  # Shorter timeout for more responsive heartbeats
                    yield f"data: {json.dumps(msg)}\n\n"
                    timeout_count = 0
                except queue.Empty:
                    timeout_count += 1
                    # Send heartbeat every 0.5 seconds to keep connection alive
                    yield f": heartbeat\n\n"
        finally:
            # Cleanup
            with progress_lock:
                if solve_id in progress_queues:
                    del progress_queues[solve_id]

    return Response(generate(), mimetype='text/event-stream')


@app.route('/solve', methods=['POST'])
def solve():
    # Get timeout from form
    no_timeout = request.form.get('no_timeout')

    if no_timeout:
        # No timeout - use a very large number (24 hours)
        timeout = 86400
    else:
        timeout_raw = request.form.get('timeout', '')
        try:
            timeout = int(timeout_raw) if timeout_raw else DEFAULT_TIMEOUT
        except ValueError:
            timeout = DEFAULT_TIMEOUT

    # Get uploaded file or textarea
    uploaded = request.files.get('file')
    text = ''
    if uploaded and uploaded.filename:
        try:
            text = uploaded.read().decode('utf-8')
        except Exception:
            flash('Failed to read uploaded file (make sure it is a text file, UTF-8).')
            return redirect(url_for('index'))
    else:
        text = request.form.get('boardtext', '')

    try:
        board = parse_text_to_board(text)
    except Exception as e:
        flash(f'Error parsing board: {e}')
        return redirect(url_for('index'))

    # Quick validation
    # Ensure there is an empty tile
    has_empty = any('.' in row for row in board)
    if not has_empty:
        flash("Board must contain an empty tile represented by '.'")
        return redirect(url_for('index'))

    # Check solvability
    try:
        solvable = is_solvable(board)
    except Exception as e:
        flash(f'Error checking solvability: {e}')
        return redirect(url_for('index'))

    if not solvable:
        flash('This puzzle is not solvable!')
        return redirect(url_for('index'))

    # Generate solve ID
    solve_id = str(int(time.time() * 1000))

    # Initialize progress queue
    with progress_lock:
        progress_queues[solve_id] = queue.Queue()
        solve_results[solve_id] = None

    # Start solver in background thread
    executor.submit(solve_in_background, board, solve_id, timeout)

    # Pass display timeout (0 for unlimited display, actual timeout for countdown)
    display_timeout = 0 if no_timeout else timeout

    # Redirect to waiting page with solve_id
    return render_template('solving.html', solve_id=solve_id, timeout=display_timeout)


@app.route('/check_result/<solve_id>')
def check_result(solve_id):
    """Check if solving is complete and return result"""
    with progress_lock:
        result = solve_results.get(solve_id)

    if result is None:
        return json.dumps({'status': 'solving'})

    # Clean up
    with progress_lock:
        if solve_id in solve_results:
            del solve_results[solve_id]

    if 'error' in result:
        return json.dumps({'status': 'error', 'message': result['error']})

    if 'boards' in result:
        # Save solution file
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = write_solution_file_boards(result['boards'], timestamp)

        return json.dumps({
            'status': 'success',
            'filename': filename,
            'timestamp': timestamp,
            'steps': len(result['boards']),
            'time_taken': result.get('time_taken', 0),
            'nodes_explored': result.get('nodes_explored', 0)
        })

    return json.dumps({'status': 'error', 'message': 'Unknown error'})


@app.route('/view_solution/<solve_id>')
def view_solution(solve_id):
    """View the solution after it's been computed"""
    filename = request.args.get('filename')
    timestamp = request.args.get('timestamp')
    steps = int(request.args.get('steps', 0))
    time_taken = float(request.args.get('time_taken', 0))
    nodes_explored = int(request.args.get('nodes_explored', 0))

    # Read the solution file to get boards
    solution_path = os.path.join('data', filename)

    if not os.path.exists(solution_path):
        flash('Solution file not found!')
        return redirect(url_for('index'))

    # Parse the solution file
    boards = []
    current_board = []

    with open(solution_path, 'r') as f:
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

    return render_template('solution.html', boards=boards, steps=len(boards),
                         filename=filename, timestamp=timestamp,
                         time_taken=time_taken, nodes_explored=nodes_explored)


@app.route('/download/<path:filename>')
def download(filename):
    # Safety: only serve files from data/ under the repository root
    data_dir = os.path.join(ROOT, 'data')
    return send_from_directory(data_dir, filename, as_attachment=True)


if __name__ == '__main__':
    # Run dev server
    app.run(host='0.0.0.0', port=5000, debug=True, threaded=True)

