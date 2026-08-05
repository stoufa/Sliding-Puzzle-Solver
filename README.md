# 🧩 Sliding Puzzle Solver

<div align="center">

![Python](https://img.shields.io/badge/Python-3-blue?logo=python&logoColor=white)
![C++](https://img.shields.io/badge/C%2B%2B-17-blue?logo=c%2B%2B&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-black?logo=flask&logoColor=white)
![Algorithms](https://img.shields.io/badge/Algorithms-IDA*%20%7C%20A*%20%7C%20GA%20%7C%20Graph-purple)
![Status](https://img.shields.io/badge/Status-Algorithm_Playground-success)

## 🎮 Slide tiles. Test algorithms. Have fun.

**A sliding-puzzle playground with practical solvers, performance experiments, and an interactive web UI.**

</div>

Solve sliding puzzles with a whole toolbox of approaches: fast Python IDA*, multithreaded C++ solvers, a constrained-piece solver, a precomputed state-graph solver for tiny boards, experimental genetic/random solvers, and a playful Flask web app. 🚀

> In short: this repo is part practical solver, part algorithm playground, part puzzle lab. 🧪

## ✨ What’s inside?

- 🐍 **Python full-puzzle solvers** based on IDA* and heuristic search
- ⚡ **C++ solvers** for better performance, including a memory-safe multithreaded version
- 🎯 **Constrained piece solver** to move one tile to a target while freezing others
- 🎲 **Board-to-board solver** to reach custom target layouts, including wildcard goals
- 🕸️ **Precomputed graph solver** for instant optimal solutions on small boards like 3×3
- 🧬 **Experimental genetic algorithm + random walk solvers** for comparison and learning
- 🌐 **Flask web app** with interactive visualization and animation

## 🎮 Puzzle format

Boards are plain text files, and `.` represents the empty slot.

- Most scripts accept **spaces or tabs** between cells
- The main optimized solver works best with the repo's generated format, which is **tab-delimited**
- `generate_sliding_puzzle_board.py` already creates files in the right format ✅

Example 4×4 puzzle:

```text
1 2 3 4
5 6 7 8
9 10 11 12
13 14 . 15
```

## 🚀 Quick start

### 1) Generate an empty board template

```bash
python3 generate_sliding_puzzle_board.py --size 4
```

This creates a timestamped **tab-delimited** file in `data/` filled with `.` placeholders.

### 2) Solve with the recommended Python solver

```bash
python3 solve_sliding_puzzle_ida_star_optimized.py data/your_puzzle.txt
```

This solver:

- uses **IDA***
- checks **solvability** before searching
- uses **Manhattan distance + linear conflict**
- writes the step-by-step solution into `data/solution_*.txt`

## ⚡ Fastest robust C++ path

If you want the best all-around native solver, use the **no-visited-state multithreaded solver**:

```bash
g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt_nv solve_sliding_puzzle_mt_no_visited.cpp
./solve_puzzle_mt_nv data/your_puzzle.txt 4
```

Why this one? ✅

- low memory usage: **O(depth)**
- multithreaded with OpenMP
- designed to avoid the memory blowups seen in visited-state versions
- recommended in the project docs for hard puzzles

## 🌐 Web app

The web app lives in `webapp/` and offers two interactive modes:

1. 🎯 **Move Specific Piece** — move one chosen tile to a target while freezing other pieces
2. 🎲 **Board to Board** — transform a start board into a custom target board, with `*` wildcards supported

### Run it

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r webapp/requirements.txt
python3 webapp/app.py
```

Then open:

```text
http://localhost:5000
```

### What the web app can do

- 🖱️ click tiles and target cells
- 🧊 freeze pieces so they cannot move
- 🎞️ animate solutions step by step
- ✅ validate boards before solving
- 🧩 solve custom target patterns with wildcards

## 🛠️ Script guide

### Core puzzle solving

| Script | Purpose |
|---|---|
| `generate_sliding_puzzle_board.py` | Create empty puzzle templates in `data/` |
| `solve_sliding_puzzle_ida_star_optimized.py` | Recommended Python full solver |
| `solve_sliding_puzzle_ida_star.py` | Earlier Python IDA* version |
| `solve_sliding_puzzle_a_star.py` | A* variant |
| `solve_sliding_puzzle_enhanced.py` | Enhanced Python solver used in comparisons |

### Constrained / custom-goal solving

| Script | Purpose |
|---|---|
| `solve_constrained_piece.py` | Move one specific piece to a target while freezing others |
| `webapp/app.py` | Flask UI for constrained solving and board-to-board solving |

Example:

```bash
python3 solve_constrained_piece.py puzzle.txt 8 1 1 1 2 3 4 --visualize
```

That means: move piece `8` to **row 1, col 1 (zero-based indexing)**, while keeping `1 2 3 4` frozen. 🎯

### Precomputed graph solver

Best for **small boards**, especially 3×3, when you want instant lookups after one build.

| Script | Purpose |
|---|---|
| `build_state_graph.py` | Build and save the full reachable-state graph |
| `solve_with_graph.py` | Solve using the saved graph |

Usage:

```bash
python3 build_state_graph.py 3
python3 solve_with_graph.py state_graph_3x3.pkl.gz puzzle.txt
```

Good news: this repo already includes `state_graph_3x3.pkl.gz`, so you can try the 3×3 graph solver immediately. ⚡

This approach is awesome for 3×3 boards and unrealistic for 4×4 because the state space explodes. 💥

### Board-to-board targets with wildcards

In the web app's **Board to Board** mode, you can use `*` as a wildcard cell.

Example target board:

```text
1 2 3
4 5 *
* * .
```

Meaning: "put `1 2 3 4 5` in the right spots, and I don't care about the rest." 🎲

Rules:

- start and target boards must have the **same dimensions**
- target may include `*` wildcards
- target may include **at most one** `.`
- target must include at least **one concrete non-empty tile**

### C++ solvers and performance work

| File | Purpose |
|---|---|
| `solve_sliding_puzzle.cpp` | Single-threaded C++ solver |
| `solve_sliding_puzzle_mt.cpp` | Multithreaded visited-state version |
| `solve_sliding_puzzle_mt_no_visited.cpp` | Recommended memory-safe multithreaded version |
| `cpp_solver_wrapper.py` | Python wrapper around C++ solver |
| `compare_both_solvers.sh` | Compile and compare the two main multithreaded C++ solvers |
| `compare_python_cpp.py` | Compare Python vs C++ performance |

### Experimental / educational scripts

| Script | Purpose |
|---|---|
| `solve_genetic_algorithm.py` | Experimental GA solver |
| `solve_random_walk.py` | Random baseline solver |
| `compare_algorithms_direct.py` | Compare IDA*, GA, and random walk |
| `compare_with_genetic.py` | Additional GA comparisons |
| `demo_visual_comparison.py` | Visual algorithm demo |
| `demo_constrained_performance.py` | Constrained solver performance demo |
| `compare_threading.py` | Threading/performance comparisons |

👉 The repo’s own docs are clear on this point: **the genetic algorithm is educational, not the best practical solver**.

## 🧠 Which solver should I use?

### Use this if you want to actually solve puzzles

- 🥇 **Python:** `solve_sliding_puzzle_ida_star_optimized.py`
- 🏎️ **C++:** `solve_sliding_puzzle_mt_no_visited.cpp` → compile to `solve_puzzle_mt_nv`

### Use this if you want a specific tile moved

- 🎯 `solve_constrained_piece.py`
- or the **web app constrained mode**

### Use this if you want a custom target pattern

- 🎲 **web app board-to-board mode**

### Use this if you solve lots of 3×3 puzzles

- 🕸️ `build_state_graph.py` + `solve_with_graph.py`

### Use this if you want to learn, compare, or experiment

- 🧬 `solve_genetic_algorithm.py`
- 🚶 `solve_random_walk.py`
- 📊 the comparison/demo scripts

## 📁 Repo highlights

```text
.
├── data/                             # puzzle inputs and saved solutions
├── webapp/                           # Flask UI + templates + docs
├── generate_sliding_puzzle_board.py  # board template generator
├── solve_sliding_puzzle_ida_star_optimized.py
├── solve_constrained_piece.py
├── build_state_graph.py
├── solve_with_graph.py
├── solve_genetic_algorithm.py
├── solve_sliding_puzzle_mt_no_visited.cpp
└── compare_*.py / compare_*.sh       # benchmarks and experiments
```

## 📚 Extra docs worth reading

This repo comes with a lot of notes and guides. Good starting points:

- `README_SOLVERS.md` — C++ solver guide
- `DOCUMENTATION_INDEX.md` — map of the larger documentation set
- `CONSTRAINED_SOLVER_GUIDE.md` — focused guide for moving one piece
- `STATE_GRAPH_GUIDE.md` — graph-based approach explained
- `README_GENETIC_ALGORITHM.md` — what the GA experiment is good for (and not good for 😄)
- `webapp/QUICKSTART.md` — fastest way to start the web UI
- `webapp/BOARD_TO_BOARD_GUIDE.md` — board-to-board mode and wildcard examples

## 🧪 Project personality

This project is fun because it does more than just “solve the 15-puzzle.” It explores:

- search algorithms
- heuristics
- memory tradeoffs
- multithreading
- interactive visualizations
- and even a few bad-but-interesting ideas on purpose 😄

## 🙌 Final recommendation

If you only try three things, make it these:

1. `python3 generate_sliding_puzzle_board.py --size 4`
2. `python3 solve_sliding_puzzle_ida_star_optimized.py data/your_puzzle.txt`
3. `python3 webapp/app.py`

That gives you the CLI workflow, the main solver, and the fun interactive UI. 🎉
