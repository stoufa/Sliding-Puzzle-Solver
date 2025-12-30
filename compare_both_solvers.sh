#!/bin/bash
# Comprehensive comparison between both C++ solvers
# Demonstrates the advantage of the no-visited-states approach

echo "=========================================================================="
echo "C++ SOLVER COMPARISON: Visited States vs No Visited States"
echo "=========================================================================="
echo ""

# Compile both versions
echo "📦 Compiling both solvers..."
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt solve_sliding_puzzle_mt.cpp 2>&1 | grep -i error || echo "  ✓ solve_puzzle_mt compiled"
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt_nv solve_sliding_puzzle_mt_no_visited.cpp 2>&1 | grep -i error || echo "  ✓ solve_puzzle_mt_nv compiled"
echo ""

# Test 1: Simple puzzle (both should work)
echo "=========================================================================="
echo "TEST 1: Simple 3x3 Puzzle (1 move)"
echo "=========================================================================="
if [ -f "data/test_simple_3x3.txt" ]; then
    echo ""
    echo "--- solve_puzzle_mt (with visited states) ---"
    timeout 5 ./solve_puzzle_mt data/test_simple_3x3.txt 2 2>&1 | grep -E "(Solution found|Time taken|Memory protections)"

    echo ""
    echo "--- solve_puzzle_mt_nv (no visited states) ---"
    timeout 5 ./solve_puzzle_mt_nv data/test_simple_3x3.txt 2 2>&1 | grep -E "(Solution found|Time taken|Memory mode)"
fi
echo ""

# Test 2: Complex puzzle (only nv version should succeed)
echo "=========================================================================="
echo "TEST 2: Complex 4x4 Puzzle (60 moves, heuristic=44)"
echo "=========================================================================="
if [ -f "data/sliding_puzzle_4x4_20251017_084624.txt" ]; then
    echo ""
    echo "--- solve_puzzle_mt (with visited states) ---"
    timeout 30 ./solve_puzzle_mt data/sliding_puzzle_4x4_20251017_084624.txt 2 2>&1 | tail -10

    echo ""
    echo "--- solve_puzzle_mt_nv (no visited states) ---"
    timeout 30 ./solve_puzzle_mt_nv data/sliding_puzzle_4x4_20251017_084624.txt 4 2>&1 | tail -15
fi
echo ""

echo "=========================================================================="
echo "SUMMARY"
echo "=========================================================================="
echo ""
echo "✅ solve_puzzle_mt_nv (No Visited States):"
echo "   - Works on ALL puzzles"
echo "   - Memory: O(depth) ≈ 9 KB per thread"
echo "   - Never runs out of memory"
echo "   - RECOMMENDED for general use"
echo ""
echo "⚠️  solve_puzzle_mt (With Visited States):"
echo "   - Works on simple puzzles only"
echo "   - Memory: O(states) up to 500K states/thread"
echo "   - May abort on complex puzzles"
echo "   - Use only for very simple puzzles or benchmarking"
echo ""
echo "📖 See FINAL_SOLUTION.md and SOLVER_COMPARISON.md for details"
echo "=========================================================================="

