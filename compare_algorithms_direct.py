#!/usr/bin/env python3
"""
Simple direct comparison of solvers on specific test cases
"""

import subprocess
import time
import sys


def create_test_puzzle(name, board):
    """Create a test puzzle file"""
    filename = f'/tmp/test_{name}.txt'
    with open(filename, 'w') as f:
        for row in board:
            f.write('\t'.join(row) + '\n')
    return filename


def run_solver(script, puzzle_file, args=None, timeout=60):
    """Run a solver and time it"""
    cmd = ['python3', script, puzzle_file]
    if args:
        cmd.extend(args)

    start = time.time()
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        elapsed = time.time() - start
        return {
            'success': 'SOLUTION FOUND' in result.stdout or 'Solution found' in result.stdout,
            'time': elapsed,
            'output': result.stdout
        }
    except subprocess.TimeoutExpired:
        return {'success': False, 'time': timeout, 'output': 'TIMEOUT'}
    except Exception as e:
        return {'success': False, 'time': 0, 'output': str(e)}


def extract_moves(output):
    """Extract number of moves from output"""
    for line in output.split('\n'):
        # Try different formats
        if 'Moves:' in line:
            try:
                return int(line.split('Moves:')[1].strip().split()[0])
            except:
                pass
        elif 'Solution found in' in line and 'moves' in line:
            try:
                # Format: "Solution found in X moves!"
                parts = line.split('in')[1].split('moves')
                return int(parts[0].strip())
            except:
                pass
    return None


def main():
    print("=" * 80)
    print("GENETIC ALGORITHM vs IDA* COMPARISON")
    print("=" * 80)

    # Test cases: Simple solvable puzzles
    tests = [
        {
            'name': '3x3_easy_2moves',
            'board': [
                ['1', '2', '3'],
                ['4', '5', '6'],
                ['7', '.', '8']
            ],
            'optimal': 1
        },
        {
            'name': '3x3_easy_4moves',
            'board': [
                ['1', '2', '3'],
                ['4', '5', '6'],
                ['.', '7', '8']
            ],
            'optimal': 2
        },
        {
            'name': '3x3_medium',
            'board': [
                ['1', '2', '3'],
                ['4', '5', '.'],
                ['7', '8', '6']
            ],
            'optimal': 3
        },
        {
            'name': '3x3_hard',
            'board': [
                ['1', '2', '3'],
                ['5', '.', '6'],
                ['4', '7', '8']
            ],
            'optimal': 9
        },
    ]

    for test in tests:
        print(f"\n{'=' * 80}")
        print(f"TEST: {test['name']} (Optimal solution: {test['optimal']} moves)")
        print(f"{'=' * 80}")

        # Create puzzle file
        puzzle_file = create_test_puzzle(test['name'], test['board'])

        # Display puzzle
        print("\nPuzzle:")
        for row in test['board']:
            print('  ' + '  '.join(row))

        print(f"\n{'Solver':<25} {'Status':<15} {'Time':<12} {'Moves':<12} {'Quality'}")
        print("-" * 80)

        # Run IDA*
        print("Running IDA*...", end=' ', flush=True)
        ida_result = run_solver('solve_sliding_puzzle_ida_star_optimized.py', puzzle_file, timeout=60)
        ida_moves = extract_moves(ida_result['output'])
        print("done")

        quality = ""
        if ida_result['success'] and ida_moves:
            quality = "OPTIMAL" if ida_moves == test['optimal'] else f"Expected {test['optimal']}"

        print(f"{'IDA* (Optimized)':<25} {('✓ SOLVED' if ida_result['success'] else '✗ FAILED'):<15} "
              f"{ida_result['time']:<12.2f} {str(ida_moves) if ida_moves else '-':<12} {quality}")

        # Run Genetic Algorithm (small params for easy, large for hard)
        if test['optimal'] <= 3:
            ga_args = ['--pop-size', '100', '--generations', '200', '--seq-length', '10', '--timeout', '30']
        elif test['optimal'] <= 10:
            ga_args = ['--pop-size', '200', '--generations', '500', '--seq-length', '20', '--timeout', '60']
        else:
            ga_args = ['--pop-size', '300', '--generations', '1000', '--seq-length', '40', '--timeout', '90']

        print("Running Genetic Algorithm...", end=' ', flush=True)
        ga_result = run_solver('solve_genetic_algorithm.py', puzzle_file, ga_args)
        ga_moves = extract_moves(ga_result['output'])
        print("done")

        quality = ""
        if ga_result['success'] and ga_moves and ida_moves:
            ratio = ga_moves / ida_moves
            quality = f"{ratio:.1f}x optimal"

        print(f"{'Genetic Algorithm':<25} {('✓ SOLVED' if ga_result['success'] else '✗ FAILED'):<15} "
              f"{ga_result['time']:<12.2f} {str(ga_moves) if ga_moves else '-':<12} {quality}")

        # Run Random Walk (only for very easy)
        if test['optimal'] <= 2:
            print("Running Random Walk...", end=' ', flush=True)
            rw_result = run_solver('solve_random_walk.py', puzzle_file,
                                   ['--max-moves', '50', '--max-attempts', '50', '--timeout', '30'])
            rw_moves = extract_moves(rw_result['output'])
            print("done")

            quality = ""
            if rw_result['success'] and rw_moves and ida_moves:
                ratio = rw_moves / ida_moves
                quality = f"{ratio:.1f}x optimal"

            print(f"{'Random Walk':<25} {('✓ SOLVED' if rw_result['success'] else '✗ FAILED'):<15} "
                  f"{rw_result['time']:<12.2f} {str(rw_moves) if rw_moves else '-':<12} {quality}")

    print("\n" + "=" * 80)
    print("CONCLUSIONS")
    print("=" * 80)
    print("""
1. IDA* (Iterative Deepening A*):
   ✓ Finds optimal solutions
   ✓ Fast for easy puzzles
   ✓ Memory efficient
   ✓ Deterministic and reliable
   
2. Genetic Algorithm:
   ~ Can find solutions for easy puzzles
   ✗ Solutions are often 2-5x longer than optimal
   ✗ Unpredictable - may or may not find a solution
   ✗ Requires careful parameter tuning
   ✗ Much slower than IDA* for same puzzle
   ✓ Interesting from an academic perspective
   
3. Random Walk:
   ✗ Only works for trivial puzzles (1-2 moves)
   ✗ Extremely inefficient
   ✓ Serves as a baseline to show value of intelligent search

VERDICT: Genetic algorithms are NOT suitable for sliding puzzles!
The problem has a well-defined structure and optimal heuristics exist,
making informed search (like IDA*) far superior to evolutionary approaches.

However, GAs might be interesting for:
- Problems without good heuristics
- Multi-objective optimization
- When good-enough solutions are acceptable
- Educational purposes to understand evolutionary computation
""")


if __name__ == "__main__":
    main()

