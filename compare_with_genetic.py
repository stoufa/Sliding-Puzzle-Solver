#!/usr/bin/env python3
"""
Comprehensive comparison of different solving approaches:
1. IDA* (Optimal, informed search)
2. Genetic Algorithm (Evolutionary, metaheuristic)
3. Random Walk (Baseline)
"""

import sys
import time
import subprocess
import json
from typing import Dict, List, Any


def run_ida_star_solver(puzzle_file: str, timeout: int = 60) -> Dict[str, Any]:
    """Run the IDA* optimized solver"""
    print("  Running IDA* solver...")
    start_time = time.time()

    try:
        result = subprocess.run(
            ['python3', 'solve_sliding_puzzle_ida_star_optimized.py', puzzle_file],
            capture_output=True,
            text=True,
            timeout=timeout
        )

        elapsed = time.time() - start_time
        output = result.stdout

        # Parse output
        nodes = 0
        moves = 0
        solution = None
        iterations = 0

        for line in output.split('\n'):
            if 'Total nodes explored:' in line:
                try:
                    nodes = int(line.split(':')[1].strip().replace(',', ''))
                except:
                    pass
            elif 'Solution found in' in line and 'moves' in line:
                try:
                    moves = int(line.split('in')[1].split('moves')[0].strip())
                except:
                    pass
            elif 'Solution:' in line:
                solution = line.split('Solution:')[1].strip()
            elif 'Iteration' in line:
                iterations += 1

        return {
            'name': 'IDA* (Optimized)',
            'success': moves > 0,
            'time': elapsed,
            'nodes': nodes,
            'moves': moves,
            'iterations': iterations,
            'solution': solution,
            'optimal': True
        }

    except subprocess.TimeoutExpired:
        return {
            'name': 'IDA* (Optimized)',
            'success': False,
            'time': timeout,
            'error': f'Timeout ({timeout}s)'
        }
    except Exception as e:
        return {
            'name': 'IDA* (Optimized)',
            'success': False,
            'error': str(e)
        }


def run_genetic_solver(puzzle_file: str, pop_size: int = 100, max_gen: int = 500,
                      seq_len: int = 40, timeout: int = 60) -> Dict[str, Any]:
    """Run the genetic algorithm solver"""
    print(f"  Running Genetic Algorithm solver (pop={pop_size}, gen={max_gen})...")
    start_time = time.time()

    try:
        result = subprocess.run(
            ['python3', 'solve_genetic_algorithm.py', puzzle_file,
             '--pop-size', str(pop_size),
             '--generations', str(max_gen),
             '--seq-length', str(seq_len),
             '--timeout', str(timeout)],
            capture_output=True,
            text=True,
            timeout=timeout + 5  # Extra buffer
        )

        elapsed = time.time() - start_time
        output = result.stdout

        # Parse output
        moves = 0
        solution = None
        evaluations = 0
        best_fitness = None

        for line in output.split('\n'):
            if 'Moves:' in line and 'SOLUTION FOUND' in output:
                try:
                    moves = int(line.split('Moves:')[1].strip())
                except:
                    pass
            elif 'Solution:' in line:
                solution = line.split('Solution:')[1].strip()
            elif 'Evaluations:' in line:
                try:
                    evaluations = int(line.split('Evaluations:')[1].strip().replace(',', ''))
                except:
                    pass
            elif 'Best fitness achieved:' in line:
                try:
                    best_fitness = float(line.split(':')[1].strip())
                except:
                    pass

        return {
            'name': 'Genetic Algorithm',
            'success': moves > 0,
            'time': elapsed,
            'evaluations': evaluations,
            'moves': moves,
            'solution': solution,
            'best_fitness': best_fitness,
            'optimal': False
        }

    except subprocess.TimeoutExpired:
        return {
            'name': 'Genetic Algorithm',
            'success': False,
            'time': timeout,
            'error': f'Timeout ({timeout}s)'
        }
    except Exception as e:
        return {
            'name': 'Genetic Algorithm',
            'success': False,
            'error': str(e)
        }


def run_random_walk(puzzle_file: str, max_moves: int = 1000, timeout: int = 60) -> Dict[str, Any]:
    """Run a simple random walk baseline"""
    print(f"  Running Random Walk baseline (max_moves={max_moves})...")
    start_time = time.time()

    try:
        result = subprocess.run(
            ['python3', 'solve_random_walk.py', puzzle_file,
             '--max-moves', str(max_moves),
             '--timeout', str(timeout)],
            capture_output=True,
            text=True,
            timeout=timeout + 5
        )

        elapsed = time.time() - start_time
        output = result.stdout

        # Parse output
        attempts = 0
        moves = 0
        solution = None

        for line in output.split('\n'):
            if 'Attempts:' in line:
                try:
                    attempts = int(line.split('Attempts:')[1].strip().replace(',', ''))
                except:
                    pass
            elif 'Moves:' in line and 'SOLUTION FOUND' in output:
                try:
                    moves = int(line.split('Moves:')[1].strip())
                except:
                    pass
            elif 'Solution:' in line:
                solution = line.split('Solution:')[1].strip()

        return {
            'name': 'Random Walk',
            'success': moves > 0,
            'time': elapsed,
            'attempts': attempts,
            'moves': moves,
            'solution': solution,
            'optimal': False
        }

    except subprocess.TimeoutExpired:
        return {
            'name': 'Random Walk',
            'success': False,
            'time': timeout,
            'error': f'Timeout ({timeout}s)'
        }
    except Exception as e:
        return {
            'name': 'Random Walk',
            'success': False,
            'error': str(e)
        }


def print_results(results: List[Dict[str, Any]]):
    """Print comparison results in a nice table"""
    print("\n" + "=" * 100)
    print("SOLVER COMPARISON RESULTS")
    print("=" * 100)

    # Header
    print(f"{'Solver':<25} {'Status':<12} {'Time (s)':<12} {'Moves':<10} {'Details':<30}")
    print("-" * 100)

    for result in results:
        name = result['name']
        status = '✓ SOLVED' if result.get('success') else '✗ FAILED'
        time_str = f"{result.get('time', 0):.2f}"
        moves = str(result.get('moves', '-'))

        # Build details string
        details = []
        if 'error' in result:
            details.append(f"Error: {result['error']}")
        if result.get('nodes'):
            details.append(f"Nodes: {result['nodes']:,}")
        if result.get('evaluations'):
            details.append(f"Evals: {result['evaluations']:,}")
        if result.get('iterations'):
            details.append(f"Iters: {result['iterations']}")
        if result.get('attempts'):
            details.append(f"Attempts: {result['attempts']:,}")
        if result.get('best_fitness') is not None:
            details.append(f"Fitness: {result['best_fitness']:.1f}")
        if result.get('optimal'):
            details.append("OPTIMAL")

        details_str = ', '.join(details) if details else '-'

        print(f"{name:<25} {status:<12} {time_str:<12} {moves:<10} {details_str:<30}")

    print("=" * 100)


def create_test_puzzles() -> Dict[str, str]:
    """Create test puzzles of varying difficulty"""
    puzzles = {
        'very_easy': [
            ['1', '2', '3'],
            ['4', '5', '6'],
            ['7', '.', '8']
        ],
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

    files = {}
    for name, board in puzzles.items():
        filename = f'/tmp/test_puzzle_{name}.txt'
        with open(filename, 'w') as f:
            for row in board:
                f.write(' '.join(row) + '\n')
        files[name] = filename

    return files


def main():
    print("=" * 100)
    print("SLIDING PUZZLE SOLVER COMPARISON: IDA* vs Genetic Algorithm vs Random Walk")
    print("=" * 100)

    # Check if puzzle file provided
    if len(sys.argv) >= 2:
        puzzle_file = sys.argv[1]
        test_name = "Custom"
        puzzles = {test_name: puzzle_file}
    else:
        # Create test puzzles
        print("\nCreating test puzzles...")
        puzzles = create_test_puzzles()
        print(f"Created {len(puzzles)} test puzzles")

    # Run comparisons
    for puzzle_name, puzzle_file in puzzles.items():
        print(f"\n{'=' * 100}")
        print(f"TESTING: {puzzle_name.upper().replace('_', ' ')} PUZZLE")
        print(f"{'=' * 100}")

        results = []

        # Run IDA* solver
        ida_result = run_ida_star_solver(puzzle_file, timeout=60)
        results.append(ida_result)

        # Run Genetic Algorithm solver
        # Adjust parameters based on difficulty
        if 'very_easy' in puzzle_name or 'easy' in puzzle_name:
            ga_result = run_genetic_solver(puzzle_file, pop_size=50, max_gen=200, seq_len=20, timeout=30)
        elif 'medium' in puzzle_name:
            ga_result = run_genetic_solver(puzzle_file, pop_size=100, max_gen=500, seq_len=40, timeout=60)
        else:
            ga_result = run_genetic_solver(puzzle_file, pop_size=150, max_gen=1000, seq_len=60, timeout=90)
        results.append(ga_result)

        # Run Random Walk (only for easy puzzles)
        if 'very_easy' in puzzle_name or 'easy' in puzzle_name:
            random_result = run_random_walk(puzzle_file, max_moves=100, timeout=30)
            results.append(random_result)

        # Print results
        print_results(results)

        # Analysis
        print("\nANALYSIS:")
        successful = [r for r in results if r.get('success')]
        if successful:
            fastest = min(successful, key=lambda r: r['time'])
            shortest = min(successful, key=lambda r: r['moves'])

            print(f"  Fastest solver: {fastest['name']} ({fastest['time']:.2f}s)")
            print(f"  Shortest path: {shortest['name']} ({shortest['moves']} moves)")

            # Compare GA vs IDA*
            ida = next((r for r in results if 'IDA*' in r['name']), None)
            ga = next((r for r in results if 'Genetic' in r['name']), None)

            if ida and ga and ida.get('success') and ga.get('success'):
                move_ratio = ga['moves'] / ida['moves'] if ida['moves'] > 0 else 0
                time_ratio = ga['time'] / ida['time'] if ida['time'] > 0 else 0

                print(f"\n  GA vs IDA* comparison:")
                print(f"    Solution quality: GA uses {move_ratio:.1f}x moves of IDA*")
                print(f"    Time efficiency: GA takes {time_ratio:.1f}x time of IDA*")

                if move_ratio < 1.5:
                    print(f"    → GA found a reasonably good solution!")
                elif move_ratio < 3.0:
                    print(f"    → GA found a solution but not optimal")
                else:
                    print(f"    → GA solution is significantly longer than optimal")
        else:
            print("  No solver found a solution for this puzzle")

    print("\n" + "=" * 100)
    print("SUMMARY")
    print("=" * 100)
    print("""
Observations about different approaches:

1. IDA* (Iterative Deepening A*):
   + Guarantees optimal solution
   + Memory efficient (uses iterative deepening)
   + Strong heuristics guide search
   - Can be slow for very hard puzzles
   - Deterministic (always same result)

2. Genetic Algorithm:
   + Can find solutions without domain knowledge
   + Parallelizable (evaluate fitness in parallel)
   + Creative approach, interesting to study
   - No optimality guarantee
   - Solution quality varies
   - May fail on hard puzzles
   - Requires parameter tuning

3. Random Walk:
   + Simplest possible approach
   + Useful baseline for comparison
   - Only works for very easy puzzles
   - Extremely inefficient
   - No guarantee of finding solution

RECOMMENDATION: Use IDA* for optimal solutions. Genetic algorithms are interesting
for educational purposes but not practical for sliding puzzles due to the existence
of efficient exact algorithms.
""")


if __name__ == "__main__":
    main()

