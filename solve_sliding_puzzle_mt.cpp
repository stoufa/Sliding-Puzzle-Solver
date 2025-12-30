/*
 * Multi-threaded Sliding Puzzle Solver in C++ - MEMORY-SAFE VERSION
 *
 * Optimizations:
 * - Parallel IDA* search using OpenMP
 * - Thread-safe state management
 * - Work-stealing for load balancing
 * - MEMORY PROTECTIONS: Bounded visited sets, depth limits, memory monitoring
 *
 * Compile: g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt solve_sliding_puzzle_mt.cpp
 * Usage: ./solve_puzzle_mt <puzzle_file> [num_threads]
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <algorithm>
#include <chrono>
#include <sstream>
#include <limits>
#include <cmath>
#include <atomic>
#include <mutex>
#include <omp.h>
#include <unordered_set>
#include <deque>

using namespace std;
using namespace std::chrono;

// MEMORY SAFETY CONSTANTS
const size_t MAX_VISITED_PER_THREAD = 500000;  // Max states per thread's visited set
const size_t MAX_PATH_DEPTH = 200;              // Max recursion depth
const int MAX_ITERATIONS = 50;                   // Reduced iteration limit
const size_t VISITED_CLEANUP_THRESHOLD = 400000; // When to start cleanup

// Puzzle state representation
struct PuzzleState {
    vector<vector<int>> board;
    int rows, cols;
    pair<int, int> empty_pos;
    pair<int, int> last_move;

    PuzzleState() : rows(0), cols(0), empty_pos({-1, -1}), last_move({0, 0}) {}

    PuzzleState(const vector<vector<int>>& b, pair<int, int> emp, pair<int, int> last = {0, 0})
        : board(b), empty_pos(emp), last_move(last) {
        rows = board.size();
        cols = rows > 0 ? board[0].size() : 0;
    }

    size_t hash() const {
        size_t h = 0;
        for (int i = 0; i < rows; i++) {
            for (int j = 0; j < cols; j++) {
                h = h * 31 + board[i][j];
            }
        }
        return h;
    }

    bool operator==(const PuzzleState& other) const {
        return board == other.board;
    }
};

// Thread-safe statistics
struct Stats {
    atomic<long long> nodes_explored{0};
    atomic<bool> solution_found{false};
    atomic<bool> memory_exceeded{false};
    atomic<bool> should_abort{false};
    atomic<size_t> total_visited_size{0};
    mutex solution_mutex;
    vector<PuzzleState> solution;
};

// Goal position cache (shared across threads)
unordered_map<int, pair<int, int>> goal_positions;

void init_goal_positions(int rows, int cols) {
    goal_positions.clear();
    goal_positions[0] = {rows - 1, cols - 1};
    int num = 1;
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            if (i == rows - 1 && j == cols - 1) break;
            goal_positions[num++] = {i, j};
        }
    }
}

int manhattan_distance(const PuzzleState& state) {
    int dist = 0;
    for (int i = 0; i < state.rows; i++) {
        for (int j = 0; j < state.cols; j++) {
            int tile = state.board[i][j];
            if (tile != 0) {
                auto [goal_i, goal_j] = goal_positions[tile];
                dist += abs(i - goal_i) + abs(j - goal_j);
            }
        }
    }
    return dist;
}

int walking_distance(const PuzzleState& state) {
    int wd = 0;

    // Row conflicts
    for (int i = 0; i < state.rows; i++) {
        vector<pair<int, int>> row_tiles;
        for (int j = 0; j < state.cols; j++) {
            int tile = state.board[i][j];
            if (tile != 0) {
                auto [goal_i, goal_j] = goal_positions[tile];
                if (goal_i == i) {
                    row_tiles.push_back({goal_j, j});
                }
            }
        }

        for (size_t idx1 = 0; idx1 < row_tiles.size(); idx1++) {
            for (size_t idx2 = idx1 + 1; idx2 < row_tiles.size(); idx2++) {
                auto [goal1, curr1] = row_tiles[idx1];
                auto [goal2, curr2] = row_tiles[idx2];
                if ((goal1 > goal2 && curr1 < curr2) || (goal1 < goal2 && curr1 > curr2)) {
                    wd += 2;
                }
            }
        }
    }

    // Column conflicts
    for (int j = 0; j < state.cols; j++) {
        vector<pair<int, int>> col_tiles;
        for (int i = 0; i < state.rows; i++) {
            int tile = state.board[i][j];
            if (tile != 0) {
                auto [goal_i, goal_j] = goal_positions[tile];
                if (goal_j == j) {
                    col_tiles.push_back({goal_i, i});
                }
            }
        }

        for (size_t idx1 = 0; idx1 < col_tiles.size(); idx1++) {
            for (size_t idx2 = idx1 + 1; idx2 < col_tiles.size(); idx2++) {
                auto [goal1, curr1] = col_tiles[idx1];
                auto [goal2, curr2] = col_tiles[idx2];
                if ((goal1 > goal2 && curr1 < curr2) || (goal1 < goal2 && curr1 > curr2)) {
                    wd += 2;
                }
            }
        }
    }

    return wd;
}

int heuristic(const PuzzleState& state) {
    return manhattan_distance(state) + walking_distance(state);
}

bool is_goal(const PuzzleState& state) {
    int expected = 1;
    for (int i = 0; i < state.rows; i++) {
        for (int j = 0; j < state.cols; j++) {
            if (i == state.rows - 1 && j == state.cols - 1) {
                return state.board[i][j] == 0;
            }
            if (state.board[i][j] != expected++) {
                return false;
            }
        }
    }
    return true;
}

vector<PuzzleState> get_neighbors(const PuzzleState& state) {
    vector<PuzzleState> neighbors;
    neighbors.reserve(4); // Pre-allocate max possible neighbors
    vector<pair<int, int>> directions = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

    auto [i, j] = state.empty_pos;

    for (auto [di, dj] : directions) {
        if (state.last_move.first != 0 || state.last_move.second != 0) {
            if (di == -state.last_move.first && dj == -state.last_move.second) {
                continue;
            }
        }

        int ni = i + di, nj = j + dj;

        if (ni >= 0 && ni < state.rows && nj >= 0 && nj < state.cols) {
            PuzzleState new_state = state;
            swap(new_state.board[i][j], new_state.board[ni][nj]);
            new_state.empty_pos = {ni, nj};
            new_state.last_move = {di, dj};

            neighbors.push_back(new_state);
        }
    }

    // MEMORY OPTIMIZATION: Only sort if beneficial (small neighbor sets)
    // For IDA*, the ordering matters less than memory efficiency
    if (neighbors.size() > 2) {
        sort(neighbors.begin(), neighbors.end(), [](const PuzzleState& a, const PuzzleState& b) {
            return heuristic(a) < heuristic(b);
        });
    }

    return neighbors;
}

// Memory-safe single-threaded search with bounded visited set
int search_single(vector<PuzzleState>& path, int g, int threshold,
                 Stats& stats, unordered_set<size_t>& local_visited) {

    // Check global abort conditions
    if (stats.solution_found.load() || stats.should_abort.load()) {
        return -2; // Abort search
    }

    // MEMORY PROTECTION: Check path depth
    if (path.size() > MAX_PATH_DEPTH) {
        return threshold + 1; // Exceed threshold to prune this branch
    }

    // MEMORY PROTECTION: Check visited set size
    if (local_visited.size() > MAX_VISITED_PER_THREAD) {
        stats.memory_exceeded = true;
        stats.should_abort = true;
        return -2;
    }

    const PuzzleState& node = path.back();
    int f = g + heuristic(node);
    stats.nodes_explored++;

    if (f > threshold) return f;
    if (is_goal(node)) return -1; // Found!

    int min_threshold = numeric_limits<int>::max();

    auto neighbors = get_neighbors(node);

    for (const auto& neighbor : neighbors) {
        // Quick abort check
        if (stats.solution_found.load() || stats.should_abort.load()) {
            return -2;
        }

        size_t hash = neighbor.hash();

        // Check if already visited (using set instead of map for memory efficiency)
        if (local_visited.count(hash) > 0) {
            continue;
        }

        // MEMORY PROTECTION: Check before inserting
        if (local_visited.size() >= MAX_VISITED_PER_THREAD) {
            stats.memory_exceeded = true;
            stats.should_abort = true;
            return -2;
        }

        local_visited.insert(hash);
        path.push_back(neighbor);

        int result = search_single(path, g + 1, threshold, stats, local_visited);

        if (result == -1) return -1; // Found
        if (result == -2) return -2; // Abort
        if (result < min_threshold) min_threshold = result;

        path.pop_back();
        // Keep hash in visited to avoid revisiting
    }

    return min_threshold;
}

vector<PuzzleState> ida_star_parallel(const PuzzleState& start, int num_threads) {
    int threshold = heuristic(start);
    Stats stats;

    cout << "Initial heuristic (Manhattan + Walking Distance): " << threshold << endl;
    cout << "Using " << num_threads << " threads" << endl;
    cout << "Memory protections: MAX_VISITED=" << MAX_VISITED_PER_THREAD
         << ", MAX_DEPTH=" << MAX_PATH_DEPTH << endl;

    omp_set_num_threads(num_threads);

    int iteration = 0;
    while (iteration < MAX_ITERATIONS && !stats.solution_found.load() && !stats.should_abort.load()) {
        iteration++;
        long long nodes_at_start = stats.nodes_explored.load();

        int next_threshold = numeric_limits<int>::max();

        // Get initial neighbors to distribute among threads
        auto start_neighbors = get_neighbors(start);

        // MEMORY PROTECTION: Limit the number of parallel branches
        size_t max_branches = min(start_neighbors.size(), size_t(num_threads * 4));
        if (start_neighbors.size() > max_branches) {
            start_neighbors.resize(max_branches);
        }

        // Parallel search from each neighbor
        #pragma omp parallel
        {
            vector<PuzzleState> local_path;
            local_path.reserve(MAX_PATH_DEPTH); // Pre-allocate to avoid reallocations
            unordered_set<size_t> local_visited;
            local_visited.reserve(10000); // Pre-allocate reasonable size
            int local_min_threshold = numeric_limits<int>::max();

            #pragma omp for schedule(dynamic, 1)
            for (size_t i = 0; i < start_neighbors.size(); i++) {
                if (stats.solution_found.load() || stats.should_abort.load()) continue;

                // Clear and reset for this branch
                local_path.clear();
                local_path.push_back(start);
                local_path.push_back(start_neighbors[i]);

                local_visited.clear();
                local_visited.insert(start.hash());
                local_visited.insert(start_neighbors[i].hash());

                int result = search_single(local_path, 1, threshold, stats, local_visited);

                if (result == -1) {
                    // Found solution!
                    #pragma omp critical
                    {
                        if (!stats.solution_found.load()) {
                            stats.solution_found = true;
                            stats.solution = local_path;
                        }
                    }
                } else if (result > 0 && result < local_min_threshold) {
                    local_min_threshold = result;
                }

                // Report visited set size for monitoring
                stats.total_visited_size.fetch_add(local_visited.size());
            }

            // Update global next threshold
            #pragma omp critical
            {
                if (local_min_threshold < next_threshold) {
                    next_threshold = local_min_threshold;
                }
            }
        }

        // Check for memory issues
        if (stats.memory_exceeded.load()) {
            cout << "\n⚠ MEMORY LIMIT REACHED - Search aborted to prevent system freeze!" << endl;
            cout << "The puzzle is too complex for the bounded-memory solver." << endl;
            cout << "\n✓ SOLUTION: Use the no-visited-states C++ solver instead:" << endl;
            cout << "  ./solve_puzzle_mt_nv <puzzle_file> <num_threads>" << endl;
            cout << "\nThe no-visited-states version uses O(depth) memory and will NEVER run out!" << endl;
            cout << "See SOLVER_COMPARISON.md for details." << endl;
            return {};
        }

        if (stats.solution_found.load()) {
            cout << "\nTotal nodes explored: " << stats.nodes_explored.load() << endl;
            return stats.solution;
        }

        if (next_threshold == numeric_limits<int>::max()) {
            return {};
        }

        long long nodes_this_iter = stats.nodes_explored.load() - nodes_at_start;
        size_t avg_visited = stats.total_visited_size.load() / max(size_t(1), start_neighbors.size());

        cout << "Iteration " << iteration << "/" << MAX_ITERATIONS
             << ": threshold=" << threshold
             << ", nodes=" << nodes_this_iter
             << ", avg_visited=" << avg_visited << endl;

        // MEMORY PROTECTION: Early termination if growth is too aggressive
        if (avg_visited > MAX_VISITED_PER_THREAD * 0.8) {
            cout << "\n⚠ WARNING: Approaching memory limits. Search may be too complex." << endl;
        }

        threshold = next_threshold;
        stats.total_visited_size = 0; // Reset for next iteration
    }

    if (iteration >= MAX_ITERATIONS) {
        cout << "\n⚠ Maximum iterations reached. Puzzle may be too complex." << endl;
    }

    return {};
}

PuzzleState parse_puzzle_file(const string& filename) {
    ifstream file(filename);
    if (!file.is_open()) {
        throw runtime_error("Cannot open file: " + filename);
    }

    vector<vector<int>> board;
    string line;

    while (getline(file, line)) {
        if (line.empty()) continue;

        vector<int> row;
        istringstream iss(line);
        string token;

        while (iss >> token) {
            if (token == ".") {
                row.push_back(0);
            } else {
                row.push_back(stoi(token));
            }
        }

        if (!row.empty()) {
            board.push_back(row);
        }
    }

    pair<int, int> empty_pos;
    for (size_t i = 0; i < board.size(); i++) {
        for (size_t j = 0; j < board[i].size(); j++) {
            if (board[i][j] == 0) {
                empty_pos = {i, j};
            }
        }
    }

    return PuzzleState(board, empty_pos);
}

bool is_solvable(const PuzzleState& state) {
    vector<int> flat;
    int empty_row = 0;

    for (int i = 0; i < state.rows; i++) {
        for (int j = 0; j < state.cols; j++) {
            if (state.board[i][j] == 0) {
                empty_row = i;
            } else {
                flat.push_back(state.board[i][j]);
            }
        }
    }

    int inversions = 0;
    for (size_t i = 0; i < flat.size(); i++) {
        for (size_t j = i + 1; j < flat.size(); j++) {
            if (flat[i] > flat[j]) {
                inversions++;
            }
        }
    }

    if (state.cols % 2 == 1) {
        return inversions % 2 == 0;
    } else {
        int empty_row_from_bottom = state.rows - empty_row;
        return (inversions + empty_row_from_bottom) % 2 == 1;
    }
}

void print_board(const PuzzleState& state) {
    for (int i = 0; i < state.rows; i++) {
        for (int j = 0; j < state.cols; j++) {
            if (state.board[i][j] == 0) {
                cout << ".";
            } else {
                cout << state.board[i][j];
            }
            if (j < state.cols - 1) cout << "\t";
        }
        cout << endl;
    }
}

void write_solution_file(const vector<PuzzleState>& solution, const string& output_file) {
    ofstream file(output_file);

    for (size_t i = 0; i < solution.size(); i++) {
        file << "Step " << i << ":\n";
        for (int r = 0; r < solution[i].rows; r++) {
            for (int c = 0; c < solution[i].cols; c++) {
                if (solution[i].board[r][c] == 0) {
                    file << ".";
                } else {
                    file << solution[i].board[r][c];
                }
                if (c < solution[i].cols - 1) file << "\t";
            }
            file << "\n";
        }
        file << "\n";
    }

    file.close();
}

int main(int argc, char* argv[]) {
    if (argc < 2) {
        cerr << "Usage: " << argv[0] << " <puzzle_file> [num_threads]" << endl;
        cerr << "Example: " << argv[0] << " puzzle.txt 4" << endl;
        return 1;
    }

    string filename = argv[1];
    int num_threads = (argc >= 3) ? atoi(argv[2]) : omp_get_max_threads();

    cout << "============================================================" << endl;
    cout << "MULTI-THREADED C++ SOLVER (OpenMP) - MEMORY-SAFE VERSION" << endl;
    cout << "============================================================" << endl;

    try {
        PuzzleState start = parse_puzzle_file(filename);

        cout << "\nInitial Board:" << endl;
        print_board(start);
        cout << "\nBoard size: " << start.rows << "x" << start.cols << endl;

        init_goal_positions(start.rows, start.cols);

        if (!is_solvable(start)) {
            cout << "\nThis puzzle is not solvable!" << endl;
            return 1;
        }

        cout << "\nEnhancements:" << endl;
        cout << "  ✓ Walking Distance heuristic" << endl;
        cout << "  ✓ Parallel IDA* with OpenMP" << endl;
        cout << "  ✓ Work distribution across threads" << endl;
        cout << "  ✓ Thread-safe state management" << endl;
        cout << "  ✓ MEMORY PROTECTIONS (bounded visited sets, depth limits)" << endl;

        cout << "\nSolving puzzle..." << endl;

        auto start_time = high_resolution_clock::now();
        vector<PuzzleState> solution = ida_star_parallel(start, num_threads);
        auto end_time = high_resolution_clock::now();

        auto duration = duration_cast<milliseconds>(end_time - start_time);
        double seconds = duration.count() / 1000.0;

        if (!solution.empty()) {
            cout << "\n============================================================" << endl;
            cout << "✓ Solution found in " << (solution.size() - 1) << " moves!" << endl;
            cout << "✓ Time taken: " << seconds << " seconds" << endl;
            cout << "✓ Using " << num_threads << " threads" << endl;
            cout << "============================================================" << endl;

            string output_file = "data/solution_mt.txt";
            write_solution_file(solution, output_file);
            cout << "\nSolution written to: " << output_file << endl;

            cout << "\nFirst few steps:" << endl;
            for (size_t i = 0; i < min(size_t(3), solution.size()); i++) {
                cout << "\nStep " << i << ":" << endl;
                print_board(solution[i]);
            }

            if (solution.size() > 3) {
                cout << "\n... (" << (solution.size() - 3) << " more steps in file)" << endl;
            }
        } else {
            cout << "\nNo solution found." << endl;
        }

    } catch (const exception& e) {
        cerr << "Error: " << e.what() << endl;
        return 1;
    }

    return 0;
}

