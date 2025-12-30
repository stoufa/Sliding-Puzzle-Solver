#!/usr/bin/env python3
"""
Compare the performance of the original and enhanced solvers.
"""

import sys
import time
import subprocess

def create_test_puzzle(difficulty='medium'):
    """Create a test puzzle file"""
    puzzles = {
        'easy': [
            ['1', '2', '3'],
            ['4', '5', '.'],
            ['7', '8', '6']
        ],
        'medium': [
            ['8', '6', '7'],
            ['2', '5', '4'],
            ['3', '.', '1']
        ],
        'hard': [
            ['6', '4', '7'],
            ['8', '5', '.'],
            ['3', '2', '1']
        ]
    }

    board = puzzles.get(difficulty, puzzles['medium'])
    filename = f'/tmp/test_puzzle_{difficulty}.txt'

    with open(filename, 'w') as f:
        for row in board:
            f.write('\t'.join(row) + '\n')

    return filename

def run_solver(script_name, puzzle_file):
    """Run a solver and capture stats"""
    start_time = time.time()

    try:
        result = subprocess.run(
            ['python3', script_name, puzzle_file],
            capture_output=True,
            text=True,
            timeout=60
        )

        elapsed = time.time() - start_time

        # Extract statistics from output
        output = result.stdout
        nodes = 0
        moves = 0
        iterations = 0

        for line in output.split('\n'):
            if 'Total nodes explored:' in line:
                nodes = int(line.split(':')[1].strip().replace(',', ''))
            elif 'Solution found in' in line and 'moves' in line:
                moves = int(line.split('in')[1].split('moves')[0].strip())
            elif 'Iteration' in line:
                iterations += 1

        return {
            'success': True,
            'time': elapsed,
            'nodes': nodes,
            'moves': moves,
            'iterations': iterations,
            'output': output
        }

    except subprocess.TimeoutExpired:
        return {
            'success': False,
            'time': 60.0,
            'error': 'Timeout (60s)'
        }
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def main():
    print("=" * 70)
    print("SLIDING PUZZLE SOLVER COMPARISON")
    print("=" * 70)

    difficulties = ['easy', 'medium', 'hard']

    for diff in difficulties:
        print(f"\n{'=' * 70}")
        print(f"TESTING: {diff.upper()} PUZZLE")
        print(f"{'=' * 70}")

        # Create puzzle
        puzzle_file = create_test_puzzle(diff)
        print(f"\nPuzzle file: {puzzle_file}")

        with open(puzzle_file, 'r') as f:
            print("\nPuzzle:")
            print(f.read())

        # Test original solver
        print("\n--- ORIGINAL SOLVER (Linear Conflict) ---")
        result_old = run_solver('solve_sliding_puzzle_ida_star_optimized.py', puzzle_file)

        if result_old['success']:
            print(f"✓ Solution found!")
            print(f"  Time:       {result_old['time']:.3f}s")
            print(f"  Nodes:      {result_old['nodes']:,}")
            print(f"  Moves:      {result_old['moves']}")
            print(f"  Iterations: {result_old['iterations']}")
        else:
            print(f"✗ Failed: {result_old.get('error', 'Unknown error')}")

        # Test enhanced solver
        print("\n--- ENHANCED SOLVER (Walking Distance) ---")
        result_new = run_solver('solve_sliding_puzzle_enhanced.py', puzzle_file)

        if result_new['success']:
            print(f"✓ Solution found!")
            print(f"  Time:       {result_new['time']:.3f}s")
            print(f"  Nodes:      {result_new['nodes']:,}")
            print(f"  Moves:      {result_new['moves']}")
            print(f"  Iterations: {result_new['iterations']}")
        else:
            print(f"✗ Failed: {result_new.get('error', 'Unknown error')}")

        # Show comparison
        if result_old['success'] and result_new['success']:
            print("\n--- COMPARISON ---")
            speedup = result_old['time'] / result_new['time'] if result_new['time'] > 0 else 0
            node_reduction = 100 * (1 - result_new['nodes'] / result_old['nodes']) if result_old['nodes'] > 0 else 0

            print(f"  Speedup:        {speedup:.2f}x")
            print(f"  Node reduction: {node_reduction:.1f}%")

            if speedup > 1:
                print(f"  → Enhanced solver is {speedup:.2f}x FASTER! ⚡")
            elif speedup < 1:
                print(f"  → Original solver is {1/speedup:.2f}x faster")
            else:
                print(f"  → Similar performance")

    print(f"\n{'=' * 70}")
    print("COMPARISON COMPLETE")
    print(f"{'=' * 70}\n")

if __name__ == '__main__':
    main()

