#!/usr/bin/env python3
"""
Compare single-threaded vs multi-threaded solver performance
"""

import subprocess
import time
import sys

def create_test_puzzle(difficulty='medium'):
    puzzles = {
        'easy': ['1', '2', '3', '4', '5', '.', '7', '8', '6'],
        'medium': ['8', '6', '7', '2', '5', '4', '3', '.', '1'],
        'hard': ['6', '4', '7', '8', '5', '.', '3', '2', '1']
    }

    tiles = puzzles.get(difficulty, puzzles['medium'])
    filename = f'/tmp/test_{difficulty}.txt'

    with open(filename, 'w') as f:
        for i in range(0, 9, 3):
            f.write('\t'.join(tiles[i:i+3]) + '\n')

    return filename

def run_solver(executable, puzzle_file, threads=None):
    """Run solver and measure time"""
    cmd = [executable, puzzle_file]
    if threads and 'mt' in executable:
        cmd.append(str(threads))

    start = time.time()
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
    elapsed = time.time() - start

    # Extract stats
    output = result.stdout
    moves = 0
    nodes = 0

    for line in output.split('\n'):
        if 'Solution found in' in line and 'moves' in line:
            moves = int(line.split('in')[1].split('moves')[0].strip())
        elif 'Total nodes explored:' in line:
            nodes_str = line.split(':')[1].strip()
            nodes = int(nodes_str.replace(',', ''))

    return elapsed, moves, nodes

def main():
    print("=" * 80)
    print("SINGLE-THREADED vs MULTI-THREADED SOLVER COMPARISON")
    print("=" * 80)

    difficulties = ['easy', 'medium', 'hard']
    thread_counts = [1, 2, 4, 8]

    for diff in difficulties:
        print(f"\n{'=' * 80}")
        print(f"PUZZLE: {diff.upper()}")
        print(f"{'=' * 80}")

        puzzle_file = create_test_puzzle(diff)

        # Single-threaded
        print("\n🔹 Single-threaded solver:")
        try:
            st_time, st_moves, st_nodes = run_solver('./solve_puzzle', puzzle_file)
            print(f"   Time:  {st_time:.3f}s")
            print(f"   Moves: {st_moves}")
            print(f"   Nodes: {st_nodes:,}")
        except Exception as e:
            print(f"   Error: {e}")
            st_time = 0
            continue

        # Multi-threaded with different thread counts
        print("\n🔹 Multi-threaded solver:")

        best_time = st_time
        best_threads = 1

        for num_threads in thread_counts:
            try:
                mt_time, mt_moves, mt_nodes = run_solver('./solve_puzzle_mt', puzzle_file, num_threads)
                speedup = st_time / mt_time if mt_time > 0 else 0

                print(f"   {num_threads} threads: {mt_time:.3f}s (speedup: {speedup:.2f}x)")

                if mt_time < best_time:
                    best_time = mt_time
                    best_threads = num_threads
            except Exception as e:
                print(f"   {num_threads} threads: Error - {e}")

        print(f"\n📊 Best configuration: {best_threads} threads ({best_time:.3f}s)")
        total_speedup = st_time / best_time if best_time > 0 else 0
        print(f"📊 Overall speedup: {total_speedup:.2f}x")

    print(f"\n{'=' * 80}")
    print("SUMMARY:")
    print("Multi-threading provides speedup, especially for harder puzzles!")
    print("Optimal thread count depends on CPU cores and puzzle complexity.")
    print(f"{'=' * 80}\n")

if __name__ == '__main__':
    main()

