#!/usr/bin/env python3
"""
Genetic Algorithm Solver for Sliding Puzzle

This solver uses a genetic algorithm approach:
- Population: Sets of move sequences
- Fitness: How close the resulting board is to the goal state
- Selection: Tournament selection
- Crossover: Combining move sequences
- Mutation: Random move changes

Note: GA is generally not optimal for sliding puzzles but interesting to compare!
"""

import sys
import random
import time
from typing import List, Tuple, Optional
from collections import deque


class SlidingPuzzleGA:
    def __init__(self, board: List[List[str]]):
        self.initial_board = [row[:] for row in board]
        self.rows = len(board)
        self.cols = len(board[0]) if board else 0
        self.moves_map = {'U': (-1, 0), 'D': (1, 0), 'L': (0, -1), 'R': (0, 1)}
        self.move_names = list(self.moves_map.keys())

        # Precompute goal positions
        self.goal_positions = {}
        self.goal_positions['.'] = (self.rows - 1, self.cols - 1)
        num = 1
        for i in range(self.rows):
            for j in range(self.cols):
                if i == self.rows - 1 and j == self.cols - 1:
                    break
                self.goal_positions[str(num)] = (i, j)
                num += 1

        # Statistics
        self.evaluations = 0
        self.best_fitness_history = []

    def find_empty(self, board: List[List[str]]) -> Tuple[int, int]:
        """Find the position of the empty tile"""
        for i in range(self.rows):
            for j in range(self.cols):
                if board[i][j] == '.':
                    return (i, j)
        return (0, 0)

    def manhattan_distance(self, board: List[List[str]]) -> int:
        """Calculate Manhattan distance heuristic"""
        distance = 0
        for i in range(self.rows):
            for j in range(self.cols):
                tile = board[i][j]
                if tile != '.':
                    goal_pos = self.goal_positions.get(tile)
                    if goal_pos:
                        distance += abs(i - goal_pos[0]) + abs(j - goal_pos[1])
        return distance

    def fitness(self, moves: List[str]) -> float:
        """
        Fitness function: Lower is better
        - Primarily based on Manhattan distance to goal
        - Penalty for excessive moves
        - Bonus for being close to goal
        """
        board = [row[:] for row in self.initial_board]

        # Apply moves
        for move in moves:
            board = self.apply_move(board, move)
            if board is None:
                # Invalid move sequence - heavy penalty
                return 999999

        self.evaluations += 1

        # Calculate Manhattan distance
        md = self.manhattan_distance(board)

        # Check if solved
        if md == 0:
            return -len(moves)  # Negative so smaller is better, prefer shorter solutions

        # Fitness = manhattan distance + move penalty
        move_penalty = len(moves) * 0.1
        return md + move_penalty

    def apply_move(self, board: List[List[str]], move: str) -> Optional[List[List[str]]]:
        """Apply a single move to the board"""
        if move not in self.moves_map:
            return None

        empty_pos = self.find_empty(board)
        dy, dx = self.moves_map[move]
        new_y, new_x = empty_pos[0] + dy, empty_pos[1] + dx

        # Check bounds
        if not (0 <= new_y < self.rows and 0 <= new_x < self.cols):
            return None

        # Make move
        new_board = [row[:] for row in board]
        new_board[empty_pos[0]][empty_pos[1]] = new_board[new_y][new_x]
        new_board[new_y][new_x] = '.'

        return new_board

    def is_solved(self, board: List[List[str]]) -> bool:
        """Check if the puzzle is solved"""
        return self.manhattan_distance(board) == 0

    def random_individual(self, length: int) -> List[str]:
        """Create a random sequence of moves"""
        return [random.choice(self.move_names) for _ in range(length)]

    def initialize_population(self, pop_size: int, chromosome_length: int) -> List[List[str]]:
        """Create initial population with some smart moves"""
        population = []

        # Half random, half greedy-biased
        for i in range(pop_size):
            if i < pop_size // 2:
                # Pure random
                individual = self.random_individual(chromosome_length)
            else:
                # Greedy-biased: try to make moves that reduce Manhattan distance
                individual = self.greedy_biased_individual(chromosome_length)
            population.append(individual)

        return population

    def greedy_biased_individual(self, length: int) -> List[str]:
        """Create an individual biased towards moves that improve fitness"""
        moves = []
        board = [row[:] for row in self.initial_board]

        for _ in range(length):
            # 70% chance to try a greedy move, 30% random
            if random.random() < 0.7:
                best_move = self.get_greedy_move(board)
                if best_move:
                    moves.append(best_move)
                    board = self.apply_move(board, best_move)
                    if board is None:
                        board = [row[:] for row in self.initial_board]
                        for m in moves[:-1]:
                            board = self.apply_move(board, m)
                else:
                    moves.append(random.choice(self.move_names))
            else:
                moves.append(random.choice(self.move_names))

        return moves

    def get_greedy_move(self, board: List[List[str]]) -> Optional[str]:
        """Get the move that most reduces Manhattan distance"""
        best_move = None
        best_dist = float('inf')

        for move in self.move_names:
            new_board = self.apply_move(board, move)
            if new_board:
                dist = self.manhattan_distance(new_board)
                if dist < best_dist:
                    best_dist = dist
                    best_move = move

        return best_move

    def tournament_selection(self, population: List[List[str]], fitnesses: List[float],
                            tournament_size: int = 3) -> List[str]:
        """Select individual using tournament selection"""
        tournament_idx = random.sample(range(len(population)), tournament_size)
        best_idx = min(tournament_idx, key=lambda i: fitnesses[i])
        return population[best_idx][:]

    def crossover(self, parent1: List[str], parent2: List[str]) -> Tuple[List[str], List[str]]:
        """Single-point crossover"""
        if len(parent1) == 0 or len(parent2) == 0:
            return parent1[:], parent2[:]

        # Use the shorter length
        length = min(len(parent1), len(parent2))
        if length <= 1:
            return parent1[:], parent2[:]

        point = random.randint(1, length - 1)

        child1 = parent1[:point] + parent2[point:length]
        child2 = parent2[:point] + parent1[point:length]

        return child1, child2

    def mutate(self, individual: List[str], mutation_rate: float) -> List[str]:
        """Mutate individual by randomly changing moves"""
        mutated = individual[:]
        for i in range(len(mutated)):
            if random.random() < mutation_rate:
                mutated[i] = random.choice(self.move_names)
        return mutated

    def adaptive_mutation_rate(self, generation: int, max_generations: int,
                              base_rate: float = 0.1) -> float:
        """Increase mutation rate as generations progress to escape local optima"""
        return base_rate + (0.3 * generation / max_generations)

    def solve(self, population_size: int = 100, max_generations: int = 500,
             initial_chromosome_length: int = 30, mutation_rate: float = 0.1,
             elitism_count: int = 2, timeout: int = 60) -> Optional[List[str]]:
        """
        Main genetic algorithm solver

        Args:
            population_size: Number of individuals in population
            max_generations: Maximum number of generations
            initial_chromosome_length: Starting length of move sequences
            mutation_rate: Probability of mutation
            elitism_count: Number of best individuals to keep
            timeout: Maximum time in seconds
        """
        start_time = time.time()
        chromosome_length = initial_chromosome_length

        print(f"Genetic Algorithm Solver")
        print(f"Population: {population_size}, Max Generations: {max_generations}")
        print(f"Initial sequence length: {chromosome_length}")
        print(f"Mutation rate: {mutation_rate}, Elitism: {elitism_count}")
        print("-" * 70)

        # Initialize population
        population = self.initialize_population(population_size, chromosome_length)
        best_solution = None
        best_fitness_ever = float('inf')
        generations_without_improvement = 0

        for generation in range(max_generations):
            # Check timeout
            if time.time() - start_time > timeout:
                print(f"\nTimeout reached ({timeout}s)")
                break

            # Evaluate fitness
            fitnesses = [self.fitness(ind) for ind in population]

            # Find best
            best_idx = min(range(len(fitnesses)), key=lambda i: fitnesses[i])
            best_fitness = fitnesses[best_idx]
            best_individual = population[best_idx]

            # Track best ever
            if best_fitness < best_fitness_ever:
                best_fitness_ever = best_fitness
                best_solution = best_individual[:]
                generations_without_improvement = 0

                # Check if solved
                if best_fitness < 0:  # Negative means solved
                    print(f"\n✓ Solution found in generation {generation + 1}!")
                    print(f"  Moves: {len(best_individual)}")
                    print(f"  Evaluations: {self.evaluations:,}")
                    return best_individual
            else:
                generations_without_improvement += 1

            self.best_fitness_history.append(best_fitness_ever)

            # Print progress
            if generation % 10 == 0 or generation < 5:
                elapsed = time.time() - start_time
                print(f"Gen {generation + 1:4d}: Best fitness={best_fitness:.1f}, "
                      f"Avg={sum(fitnesses)/len(fitnesses):.1f}, "
                      f"Evals={self.evaluations:,}, Time={elapsed:.1f}s")

            # Adaptive chromosome length
            if generations_without_improvement > 20 and chromosome_length < 100:
                chromosome_length = min(chromosome_length + 10, 100)
                generations_without_improvement = 0
                print(f"  → Increasing sequence length to {chromosome_length}")

            # Adaptive mutation
            current_mutation_rate = self.adaptive_mutation_rate(generation, max_generations, mutation_rate)

            # Create next generation
            new_population = []

            # Elitism: keep best individuals
            elite_indices = sorted(range(len(fitnesses)), key=lambda i: fitnesses[i])[:elitism_count]
            for idx in elite_indices:
                new_population.append(population[idx][:])

            # Generate rest of population
            while len(new_population) < population_size:
                # Selection
                parent1 = self.tournament_selection(population, fitnesses)
                parent2 = self.tournament_selection(population, fitnesses)

                # Crossover
                if random.random() < 0.8:  # 80% crossover rate
                    child1, child2 = self.crossover(parent1, parent2)
                else:
                    child1, child2 = parent1[:], parent2[:]

                # Extend if needed
                while len(child1) < chromosome_length:
                    child1.append(random.choice(self.move_names))
                while len(child2) < chromosome_length:
                    child2.append(random.choice(self.move_names))

                # Mutation
                child1 = self.mutate(child1, current_mutation_rate)
                child2 = self.mutate(child2, current_mutation_rate)

                new_population.append(child1)
                if len(new_population) < population_size:
                    new_population.append(child2)

            population = new_population

        print(f"\nSearch completed:")
        print(f"  Best fitness achieved: {best_fitness_ever:.1f}")
        print(f"  Total evaluations: {self.evaluations:,}")
        print(f"  Time elapsed: {time.time() - start_time:.2f}s")

        return best_solution


def read_puzzle(filename: str) -> List[List[str]]:
    """Read puzzle from file"""
    board = []
    with open(filename, 'r') as f:
        for line in f:
            line = line.strip()
            if line:
                # Handle both space and tab separated
                row = line.replace('\t', ' ').split()
                if row:
                    board.append(row)
    return board


def print_board(board: List[List[str]]):
    """Pretty print the board"""
    for row in board:
        print(' '.join(f"{tile:>2}" for tile in row))


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 solve_genetic_algorithm.py <puzzle_file> [options]")
        print("\nOptions:")
        print("  --pop-size <n>        Population size (default: 100)")
        print("  --generations <n>     Max generations (default: 500)")
        print("  --seq-length <n>      Initial sequence length (default: 30)")
        print("  --mutation <f>        Mutation rate (default: 0.1)")
        print("  --timeout <s>         Timeout in seconds (default: 60)")
        sys.exit(1)

    puzzle_file = sys.argv[1]

    # Parse options
    pop_size = 100
    max_gen = 500
    seq_len = 30
    mutation = 0.1
    timeout = 60

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == '--pop-size' and i + 1 < len(sys.argv):
            pop_size = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--generations' and i + 1 < len(sys.argv):
            max_gen = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--seq-length' and i + 1 < len(sys.argv):
            seq_len = int(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--mutation' and i + 1 < len(sys.argv):
            mutation = float(sys.argv[i + 1])
            i += 2
        elif sys.argv[i] == '--timeout' and i + 1 < len(sys.argv):
            timeout = int(sys.argv[i + 1])
            i += 2
        else:
            i += 1

    # Read puzzle
    board = read_puzzle(puzzle_file)

    print("Initial board:")
    print_board(board)
    print()

    # Solve
    solver = SlidingPuzzleGA(board)
    solution = solver.solve(
        population_size=pop_size,
        max_generations=max_gen,
        initial_chromosome_length=seq_len,
        mutation_rate=mutation,
        timeout=timeout
    )

    if solution and solver.fitness(solution) < 0:
        print("\n" + "=" * 70)
        print("SOLUTION FOUND!")
        print("=" * 70)
        print(f"Moves: {len(solution)}")
        print(f"Solution: {' '.join(solution)}")

        # Verify solution
        board_copy = [row[:] for row in board]
        print("\nVerifying solution:")
        for move in solution:
            board_copy = solver.apply_move(board_copy, move)

        print_board(board_copy)

        if solver.is_solved(board_copy):
            print("\n✓ Solution verified successfully!")
        else:
            print("\n✗ Solution verification failed!")
    else:
        print("\n" + "=" * 70)
        print("NO SOLUTION FOUND")
        print("=" * 70)
        print("Genetic algorithms may not find optimal solutions for complex puzzles.")
        print("Try increasing --generations, --pop-size, or --seq-length")

        if solution:
            print(f"\nBest attempt had fitness: {solver.fitness(solution):.1f}")


if __name__ == "__main__":
    main()

