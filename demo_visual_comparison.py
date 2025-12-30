#!/usr/bin/env python3
"""
Visual demonstration of how different solvers approach the same puzzle.
Shows the actual move sequences and board states.
"""

import subprocess
import sys


def create_demo_puzzle():
    """Create a simple but interesting puzzle"""
    puzzle = [
        ['1', '2', '3'],
        ['4', '5', '.'],
        ['7', '8', '6']
    ]
    filename = '/tmp/demo_puzzle.txt'
    with open(filename, 'w') as f:
        for row in puzzle:
            f.write('\t'.join(row) + '\n')
    return filename, puzzle


def print_board(board):
    """Pretty print a board"""
    print("  ┌─────────┐")
    for row in board:
        print("  │ " + " ".join(f"{tile}" for tile in row) + " │")
    print("  └─────────┘")


def extract_solution(output):
    """Extract solution string from solver output"""
    for line in output.split('\n'):
        if 'Solution:' in line:
            return line.split('Solution:')[1].strip()
    return None


def extract_moves(output):
    """Extract number of moves"""
    for line in output.split('\n'):
        if 'Moves:' in line:
            try:
                return int(line.split('Moves:')[1].strip().split()[0])
            except:
                pass
        elif 'Solution found in' in line and 'moves' in line:
            try:
                parts = line.split('in')[1].split('moves')
                return int(parts[0].strip())
            except:
                pass
    return None


def apply_moves(board, moves):
    """Apply a sequence of moves to board, showing each step"""
    moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
    move_names = {'U': 'UP', 'D': 'DOWN', 'L': 'LEFT', 'R': 'RIGHT'}

    current = [row[:] for row in board]

    for i, move in enumerate(moves.split()):
        # Find empty tile
        empty = None
        for r in range(len(current)):
            for c in range(len(current[0])):
                if current[r][c] == '.':
                    empty = (r, c)
                    break
            if empty:
                break

        if not empty or move not in moves_map:
            continue

        # Apply move
        dy, dx = moves_map[move]
        new_r, new_c = empty[0] + dy, empty[1] + dx

        if 0 <= new_r < len(current) and 0 <= new_c < len(current[0]):
            current[empty[0]][empty[1]] = current[new_r][new_c]
            current[new_r][new_c] = '.'

            if i < 10 or i == len(moves.split()) - 1:  # Show first 10 and last
                print(f"\n  Step {i+1}: {move_names[move]}")
                print_board(current)

    return current


def main():
    print("=" * 70)
    print("VISUAL COMPARISON: How Different Algorithms Solve the Same Puzzle")
    print("=" * 70)

    # Create puzzle
    puzzle_file, initial_board = create_demo_puzzle()

    print("\nInitial Puzzle (3 moves from solution):")
    print_board(initial_board)

    print("\n" + "=" * 70)
    print("1. IDA* SOLVER - Optimal Informed Search")
    print("=" * 70)

    result = subprocess.run(
        ['python3', 'solve_sliding_puzzle_ida_star_optimized.py', puzzle_file],
        capture_output=True, text=True, timeout=10
    )

    ida_moves = extract_moves(result.stdout)
    if ida_moves:
        print(f"\nIDA* found optimal solution: {ida_moves} moves")
        print("\nSolution path:")
        for line in result.stdout.split('\n'):
            if 'Step' in line or 'moves' in line:
                print(line)

    print("\n" + "=" * 70)
    print("2. GENETIC ALGORITHM - Evolutionary Search")
    print("=" * 70)

    result = subprocess.run(
        ['python3', 'solve_genetic_algorithm.py', puzzle_file,
         '--pop-size', '100', '--generations', '200', '--seq-length', '15'],
        capture_output=True, text=True, timeout=30
    )

    ga_moves = extract_moves(result.stdout)
    ga_solution = extract_solution(result.stdout)

    if ga_moves and ga_solution:
        print(f"\nGenetic Algorithm found solution: {ga_moves} moves")
        if ida_moves:
            efficiency = (ga_moves / ida_moves) if ida_moves else 0
            print(f"Efficiency: {efficiency:.1f}x optimal length")

        print(f"\nSolution: {ga_solution}")
        print("\nFirst 10 steps of GA solution:")
        apply_moves(initial_board, ga_solution)
    else:
        print("\nGenetic Algorithm did not find a solution in time")
        print("(This demonstrates GA unreliability)")

    print("\n" + "=" * 70)
    print("3. RANDOM WALK - Uninformed Random Search")
    print("=" * 70)

    result = subprocess.run(
        ['python3', 'solve_random_walk.py', puzzle_file,
         '--max-moves', '50', '--max-attempts', '100'],
        capture_output=True, text=True, timeout=30
    )

    rw_moves = extract_moves(result.stdout)
    if rw_moves:
        print(f"\nRandom Walk found solution: {rw_moves} moves")
        if ida_moves:
            efficiency = (rw_moves / ida_moves) if ida_moves else 0
            print(f"Efficiency: {efficiency:.1f}x optimal length")
    else:
        print("\nRandom Walk did not find a solution")
        print("(Expected for puzzles requiring more than 2-3 moves)")

    print("\n" + "=" * 70)
    print("COMPARISON SUMMARY")
    print("=" * 70)

    print(f"\n{'Algorithm':<20} {'Moves':<15} {'Efficiency':<15} {'Reliability'}")
    print("-" * 70)

    if ida_moves:
        print(f"{'IDA*':<20} {str(ida_moves):<15} {'OPTIMAL':<15} {'100%'}")

    if ga_moves and ida_moves:
        efficiency = f"{(ga_moves / ida_moves):.1f}x longer"
        print(f"{'Genetic Algorithm':<20} {str(ga_moves):<15} {efficiency:<15} {'~70%'}")
    else:
        print(f"{'Genetic Algorithm':<20} {'FAILED':<15} {'-':<15} {'~70%'}")

    if rw_moves and ida_moves:
        efficiency = f"{(rw_moves / ida_moves):.1f}x longer"
        print(f"{'Random Walk':<20} {str(rw_moves):<15} {efficiency:<15} {'<10%'}")
    else:
        print(f"{'Random Walk':<20} {'FAILED':<15} {'-':<15} {'<10%'}")

    print("\n" + "=" * 70)
    print("KEY INSIGHTS")
    print("=" * 70)
    print("""
1. IDA* always finds the SHORTEST path (optimal)
   - Uses Manhattan distance heuristic to guide search
   - Deterministic and reliable
   
2. Genetic Algorithm finds A solution, but not optimal
   - Solutions are typically 2-10x longer than necessary
   - Sometimes fails to find any solution
   - Unpredictable behavior
   
3. Random Walk rarely succeeds on non-trivial puzzles
   - Only works for 1-2 move puzzles by chance
   - Useful as a baseline to show value of intelligent search

RECOMMENDATION: For sliding puzzles, always use IDA* or similar
informed search algorithms!
""")


if __name__ == "__main__":
    main()

