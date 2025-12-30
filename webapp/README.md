# Sliding Puzzle Solver - Web UI

This small Flask app wraps the existing IDA* sliding puzzle solver to provide a simple web UI.

## Quick start

1. Create a virtualenv and install requirements:

   ```bash
   python3 -m venv venv
   source venv/bin/activate
   pip install -r webapp/requirements.txt
   ```

2. Run the web app (development server):

   ```bash
   python3 webapp/app.py
   ```

3. Open http://localhost:5000 in your browser.

## Usage

- Paste a board into the textarea or upload a text file in the same format used by existing `data/*.txt` files (rows separated by newline; cells separated by tabs or spaces; use '.' for the empty tile).
- Optionally adjust the timeout (seconds). Default 60s.
- If the puzzle is solvable, the solver will run and the solution will be displayed; a link to download the solution file will be provided and the file will be saved under `data/`.

## Notes

- The solver is CPU-bound and may take a long time for larger boards (4x4 or higher). Use a larger timeout if needed.
- The app runs the solver in a separate process so it can enforce a timeout; if the solver times out it may be terminated.

## Security / production

This is a small developer-oriented app. For production use, run behind a real WSGI server (gunicorn) and add input validation & rate limiting.

