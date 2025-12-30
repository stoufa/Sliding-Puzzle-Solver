#!/bin/bash
# Memory-Safe Solver Quick Test Script
# Tests the solver with different puzzle sizes and monitors behavior

echo "=========================================="
echo "Memory-Safe Multithreaded Solver Test"
echo "=========================================="
echo ""

# Test 1: Simple 3x3 puzzle (should solve quickly)
echo "Test 1: Simple 3x3 puzzle"
echo "--------------------------"
if [ -f "data/test_simple_3x3.txt" ]; then
    timeout 10 ./solve_puzzle_mt data/test_simple_3x3.txt 2 2>&1 | grep -E "(Solution found|Memory protections|MEMORY LIMIT)"
    echo ""
fi

# Test 2: Complex 4x4 puzzle (should trigger memory protection)
echo "Test 2: Complex 4x4 puzzle"
echo "--------------------------"
if [ -f "data/sliding_puzzle_4x4_20251017_084624.txt" ]; then
    timeout 30 ./solve_puzzle_mt data/sliding_puzzle_4x4_20251017_084624.txt 2 2>&1 | grep -E "(MEMORY LIMIT|Maximum iterations|Solution found)" | head -3
    echo ""
fi

# Monitor memory usage during execution
echo "Test 3: Memory usage monitoring"
echo "--------------------------------"
echo "Run this command to monitor memory in real-time:"
echo "  watch -n 0.5 'ps aux | grep solve_puzzle_mt | grep -v grep'"
echo ""

echo "=========================================="
echo "All tests completed!"
echo "=========================================="

