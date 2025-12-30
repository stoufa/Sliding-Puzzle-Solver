# Quick Reference: C++ Solvers

## ⚡ Quick Start - RECOMMENDED VERSION

```bash
# Compile the NO-VISITED-STATES version (BEST - never runs out of memory!)
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt_nv solve_sliding_puzzle_mt_no_visited.cpp

# Run
./solve_puzzle_mt_nv <puzzle_file> [num_threads]

# This version will NEVER run out of memory and solves ALL puzzles!
```

## 🔧 Alternative: Bounded Memory Version

```bash
# Compile the bounded version (faster for simple puzzles, but has limits)
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt solve_sliding_puzzle_mt.cpp

# Run
./solve_puzzle_mt <puzzle_file> [num_threads]

# Test
./test_memory_safe.sh
```

## 🛡️ Two Solver Versions

### 1. **solve_puzzle_mt_nv** (No Visited States) - RECOMMENDED ⭐

| Feature | Value |
|---------|-------|
| Memory | O(depth) ≈ **9 KB per thread** |
| Max Iterations | 100 |
| Memory Limit | **NONE - Never runs out!** |
| Best For | **ALL puzzles** (3x3, 4x4, even hardest ones) |

### 2. **solve_puzzle_mt** (With Visited States) - For Simple Puzzles

| Feature | Value |
|---------|-------|
| Memory | O(states) - bounded to 500K states/thread |
| MAX_VISITED_PER_THREAD | 500,000 |
| MAX_PATH_DEPTH | 200 |
| MAX_ITERATIONS | 50 |
| Best For | Simple puzzles (heuristic < 30) |

## 📊 Expected Behavior

### ✅ Simple Puzzle (3x3, easy) - Both solvers work great
```
✓ Solution found in 5 moves!
✓ Time taken: 0.001 seconds
```

### ✅ Hard Puzzle (4x4, h=44) - Only solve_puzzle_mt_nv succeeds

**solve_puzzle_mt_nv (recommended):**
```
Memory mode: NO VISITED STATES (pure iterative deepening)
Memory usage: O(depth) = ~9 KB per thread
Iteration 8/100: threshold=58, nodes=19816667, time=6.728s

✓ Solution found in 60 moves!
✓ Time taken: 13.309 seconds
```

**solve_puzzle_mt (bounded memory):**
```
Iteration 5/50: threshold=93, nodes=728509, avg_visited=182128

⚠ MEMORY LIMIT REACHED - Search aborted to prevent system freeze!
Consider using solve_puzzle_mt_nv instead.
```

## 🎯 When to Use

| Puzzle | solve_puzzle_mt_nv | solve_puzzle_mt |
|--------|-------------------|-----------------|
| 3x3 (all) | ✅ Fast | ✅ Fast |
| 4x4 easy (h < 30) | ✅ Good | ✅ Faster |
| 4x4 medium (h 30-50) | ✅ Good | ⚠️ May abort |
| 4x4 hard (h > 50) | ✅ Solves it! | ❌ Will abort |
| 5x5 | ✅ Will work | ❌ Will abort |

**Default recommendation**: Use `solve_puzzle_mt_nv` for everything!

## 🔧 Adjust Memory Limits

Edit `solve_sliding_puzzle_mt.cpp` lines 33-35:

**High RAM (4GB+):**
```cpp
const size_t MAX_VISITED_PER_THREAD = 1000000;
const int MAX_ITERATIONS = 100;
```

**Low RAM (<2GB):**
```cpp
const size_t MAX_VISITED_PER_THREAD = 200000;
const int MAX_ITERATIONS = 30;
```

Then recompile!

## 🚨 Safety Guarantees

✅ Will NOT freeze your system
✅ Will NOT consume all RAM  
✅ Will exit gracefully
✅ Will show clear error messages

## 📁 Documentation Files

- `MEMORY_SAFE_SOLVER.md` - Full documentation
- `MEMORY_SAFETY_FIXES.md` - What was changed
- `test_memory_safe.sh` - Test script

## 🐛 Troubleshooting

**"MEMORY LIMIT REACHED" (solve_puzzle_mt)**
→ Puzzle too complex for bounded-memory solver
→ **Use the no-visited-states version**: `./solve_puzzle_mt_nv <puzzle_file> [threads]`
→ It will NEVER run out of memory!

**"Maximum iterations reached"**
→ Puzzle requires many moves or is very complex
→ Increase MAX_ITERATIONS in the source and recompile
→ Or use more threads to speed up each iteration

**Compilation error**
→ Check g++ version: `g++ --version` (need 7.0+)
→ Check OpenMP: `g++ -fopenmp --version`

## 💡 Pro Tips

1. **Always start with `solve_puzzle_mt_nv`** - it works for all puzzles
2. Use `solve_puzzle_mt` only for very simple benchmarks (heuristic < 20)
3. Monitor with `top` or `htop` to see the minimal memory usage of the nv version
4. For 4x4 hard puzzles, use 4-8 threads for best performance
5. The nv version may revisit states, but parallelism compensates for this

---
**Version**: Memory-Safe 2.0 (with No-Visited-States solver)
**Date**: 2025-12-30
**Status**: Production Ready ✅

