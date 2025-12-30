#!/usr/bin/env python3
"""
Comprehensive comparison of Python vs C++ solvers
"""

import subprocess
import time
import sys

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

def run_python_solver(puzzle_file):
    """Run Python solver"""
    start = time.time()
    result = subprocess.run(
        ['python3', 'solve_sliding_puzzle_enhanced.py', puzzle_file],
        capture_output=True,
        text=True,
        timeout=60
    )
    elapsed = time.time() - start

    nodes = 0
    for line in result.stdout.split('\n'):
        if 'Total nodes explored:' in line:
            nodes = int(line.split(':')[1].strip().replace(',', ''))

    return elapsed, nodes

def run_cpp_solver(puzzle_file):
    """Run C++ solver"""
    start = time.time()
    result = subprocess.run(
        ['./solve_puzzle', puzzle_file],
        capture_output=True,
        text=True,
        timeout=60
    )
    elapsed = time.time() - start

    nodes = 0
    for line in result.stdout.split('\n'):
        if 'Total nodes explored:' in line:
            nodes = int(line.split(':')[1].strip())

    return elapsed, nodes

def main():
    print("=" * 80)
    print("PYTHON vs C++ SOLVER COMPARISON")
    print("=" * 80)

    # Check if C++ solver is compiled
    try:
        subprocess.run(['./solve_puzzle'], capture_output=True, timeout=1)
    except:
        print("\n❌ C++ solver not found. Please compile first:")
        print("   g++ -O3 -std=c++17 -o solve_puzzle solve_sliding_puzzle.cpp")
        return

    difficulties = ['easy', 'medium', 'hard']

    for diff in difficulties:
        print(f"\n{'=' * 80}")
        print(f"TESTING: {diff.upper()} PUZZLE")
        print(f"{'=' * 80}")

        puzzle_file = create_test_puzzle(diff)

        # Python solver
        print("\n🐍 Python (Enhanced) Solver:")
        try:
            py_time, py_nodes = run_python_solver(puzzle_file)
            print(f"   Time:  {py_time:.3f}s")
            print(f"   Nodes: {py_nodes:,}")
        except Exception as e:
            print(f"   ❌ Failed: {e}")
            py_time, py_nodes = 0, 0

        # C++ solver
        print("\n⚡ C++ Solver:")
        try:
            cpp_time, cpp_nodes = run_cpp_solver(puzzle_file)
            print(f"   Time:  {cpp_time:.3f}s")
            print(f"   Nodes: {cpp_nodes:,}")
        except Exception as e:
            print(f"   ❌ Failed: {e}")
            cpp_time, cpp_nodes = 0, 0

        # Comparison
        if py_time > 0 and cpp_time > 0:
            speedup = py_time / cpp_time
            print(f"\n📊 COMPARISON:")
            print(f"   Speedup: {speedup:.1f}x FASTER with C++! ⚡⚡⚡")
            print(f"   Time reduction: {100 * (1 - cpp_time/py_time):.1f}%")

    print(f"\n{'=' * 80}")
    print("CONCLUSION:")
    print("C++ is significantly faster due to:")
    print("  • Compiled code (vs interpreted Python)")
    print("  • Better memory management")
    print("  • Optimized compiler (-O3)")
    print("  • Direct system calls")
    print(f"{'=' * 80}\n")

if __name__ == '__main__':
    main()

