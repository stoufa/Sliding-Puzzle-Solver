# Test Plan - Sliding Puzzle Web UI

## 1) Manual input - small solvable 3x3
   - Paste:
     ```
     1 2 3
     4 5 6
     7 8 .
     ```
   - Expected: solvable, 0 moves (already solved), download file available with one state.

## 2) File upload - existing data file
   - Upload `data/sliding_puzzle_3x3_20251105_153750.txt`
   - Expected: solvable (if file solvable), solution displayed, download file saved in data/.

## 3) Unsolvable puzzle
   - Example modify two tiles to make it unsolvable
   - Expected: flash message "This puzzle is not solvable!"

## 4) Invalid format
   - Paste mismatched row sizes or non-numeric tokens (besides '.')
   - Expected: parsing error flash message

## 5) Timeout handling
   - Set timeout to 1 second and submit a board that will take longer
   - Expected: flash message that solver timed out

## 6) Download correctness
   - Download the solution file and verify it contains Step X blocks with tab-separated rows

## 7) Concurrency (optional)
   - Run app under gunicorn with multiple workers and submit multiple solves concurrently
   - Expected: server handles requests appropriately (note: solver processes spawn additional children)

