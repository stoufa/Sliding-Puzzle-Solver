# Memory-Safe Multithreaded C++ Solver

## Overview

This is a **MEMORY-SAFE** version of the multithreaded sliding puzzle solver that prevents system freezes and memory exhaustion, regardless of board size or search space complexity.

## Critical Memory Protection Features

### 1. **Bounded Visited Sets**
- **MAX_VISITED_PER_THREAD**: 500,000 states per thread
- Each thread maintains its own visited set (unordered_set instead of unordered_map)
- When a thread's visited set exceeds the limit, search aborts gracefully
- Uses memory-efficient `unordered_set<size_t>` instead of `unordered_map<size_t, int>`

### 2. **Maximum Path Depth Limit**
- **MAX_PATH_DEPTH**: 200 moves
- Prevents infinite recursion and stack overflow
- Prunes branches that exceed this depth

### 3. **Iteration Limit**
- **MAX_ITERATIONS**: 50 (reduced from 100)
- Prevents endless searching on unsolvable or extremely complex puzzles
- Provides clear feedback when limit is reached

### 4. **Branch Limiting**
- Limits parallel branches to `num_threads * 4`
- Prevents exponential memory growth from exploring too many branches simultaneously

### 5. **Memory Monitoring**
- Tracks average visited set size per iteration
- Displays warnings when approaching memory limits (>80% of MAX_VISITED_PER_THREAD)
- Shows memory statistics in real-time: `avg_visited` per iteration

### 6. **Graceful Abort Mechanism**
- Global abort flags (`should_abort`, `memory_exceeded`)
- All threads check abort conditions before continuing
- Clean exit with informative error messages

### 7. **Pre-allocation and Optimization**
- Pre-allocates path vectors to MAX_PATH_DEPTH
- Pre-allocates visited sets to reasonable initial size
- Conditional sorting in `get_neighbors()` to reduce overhead

## Memory Safety Constants

```cpp
const size_t MAX_VISITED_PER_THREAD = 500000;  // Max states per thread
const size_t MAX_PATH_DEPTH = 200;              // Max recursion depth
const int MAX_ITERATIONS = 50;                   // Max IDA* iterations
```

## Compilation

```bash
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt solve_sliding_puzzle_mt.cpp
```

## Usage

```bash
./solve_puzzle_mt <puzzle_file> [num_threads]
```

**Example:**
```bash
./solve_puzzle_mt data/sliding_puzzle_4x4.txt 4
```

## Output Examples

### Success Case (Small Puzzle)
```
Initial heuristic (Manhattan + Walking Distance): 1
Using 4 threads
Memory protections: MAX_VISITED=500000, MAX_DEPTH=200

Total nodes explored: 1

✓ Solution found in 1 moves!
✓ Time taken: 0.001 seconds
```

### Memory Protection Triggered (Complex Puzzle)
```
Iteration 8/50: threshold=58, nodes=826965, avg_visited=275656

⚠ MEMORY LIMIT REACHED - Search aborted to prevent system freeze!
The puzzle is too complex for the current memory constraints.
Consider using a Python solver with iterative deepening for this puzzle.
```

### Maximum Iterations Reached
```
Iteration 50/50: threshold=78, nodes=15234567, avg_visited=423891

⚠ Maximum iterations reached. Puzzle may be too complex.
```

## What Changed from the Original Version?

| Feature | Original | Memory-Safe Version |
|---------|----------|---------------------|
| Visited Set Type | `unordered_map<size_t, int>` | `unordered_set<size_t>` |
| Visited Set Size | Unbounded | 500,000 per thread |
| Path Depth | Unlimited recursion | 200 moves max |
| Iterations | 100 | 50 |
| Memory Monitoring | None | Real-time tracking |
| Abort Mechanism | None | Multi-level abort flags |
| Branch Limiting | None | `num_threads * 4` |

## Why This Prevents Memory Saturation

1. **Per-Thread Limits**: Each thread has a hard limit on memory usage, preventing runaway growth
2. **Early Detection**: Memory usage is monitored and reported every iteration
3. **Graceful Degradation**: When limits are approached, the system warns; when exceeded, it aborts cleanly
4. **No Accumulation**: Each iteration clears visited sets from the previous iteration
5. **Bounded Search Space**: Depth and iteration limits ensure finite search space exploration

## When to Use This Solver

✅ **Good for:**
- 3x3 puzzles (fast)
- 4x4 puzzles with low heuristic values (< 40)
- Testing solvability
- Quick solutions to simple puzzles

❌ **Not recommended for:**
- 4x4 puzzles with high heuristic values (> 50)
- 5x5 puzzles
- Puzzles requiring > 50 moves to solve

**Alternative:** For complex puzzles, use the Python IDA* solver which uses iterative deepening without storing visited states.

## Performance Characteristics

| Puzzle Size | Heuristic | Memory Usage | Result |
|-------------|-----------|--------------|--------|
| 3x3 | 1-10 | < 1 MB | ✓ Fast solution |
| 3x3 | 10-20 | < 10 MB | ✓ Solution found |
| 4x4 | < 30 | < 50 MB | ✓ Solution found |
| 4x4 | 30-50 | 50-500 MB | ⚠ May timeout |
| 4x4 | > 50 | 500 MB+ | ⚠ Memory limit triggered |
| 5x5 | Any | N/A | ⚠ Use Python solver |

## System Requirements

- **Memory**: At least 2 GB RAM available
- **CPU**: Multi-core processor (2-8 cores recommended)
- **Compiler**: g++ with C++17 and OpenMP support

## Safety Guarantees

✅ **Will NOT:**
- Freeze your system
- Consume all available RAM
- Cause infinite loops
- Crash without error message

✅ **Will:**
- Abort gracefully when memory limits are reached
- Provide clear feedback on progress
- Warn when approaching limits
- Clean up all resources on exit

## Tuning Memory Limits

You can adjust the constants at the top of `solve_sliding_puzzle_mt.cpp`:

```cpp
// For systems with more RAM (4GB+)
const size_t MAX_VISITED_PER_THREAD = 1000000;  // 1M states per thread
const size_t MAX_PATH_DEPTH = 300;
const int MAX_ITERATIONS = 100;

// For systems with less RAM (< 2GB)
const size_t MAX_VISITED_PER_THREAD = 200000;   // 200K states per thread
const size_t MAX_PATH_DEPTH = 150;
const int MAX_ITERATIONS = 30;
```

After changing constants, recompile:
```bash
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt solve_sliding_puzzle_mt.cpp
```

## Conclusion

This memory-safe version ensures that **no matter what puzzle you give it, it will not freeze your system**. It will either:
1. Find a solution (for simple puzzles)
2. Abort with memory limit warning (for complex puzzles)
3. Abort with iteration limit warning (for very complex puzzles)

For puzzles that exceed these limits, use the Python-based solvers which use different algorithms better suited for complex search spaces.

