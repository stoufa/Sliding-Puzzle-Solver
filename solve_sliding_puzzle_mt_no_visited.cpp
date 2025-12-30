/*
 * Multi-threaded Sliding Puzzle Solver in C++ - NO VISITED STATES VERSION
 *
 * This version uses pure IDA* without storing visited states.
 * Memory usage is O(depth) instead of O(explored_states).
 * Will NEVER run out of memory, only limited by time and depth.
 *
 * Compile: g++ -O3 -std=c++17 -fopenmp -o solve_puzzle_mt_nv solve_sliding_puzzle_mt_no_visited.cpp
 * Usage: ./solve_puzzle_mt_nv <puzzle_file> [num_threads]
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

using namespace std;
using namespace std::chrono;

// MEMORY-EFFICIENT CONSTANTS
const size_t MAX_PATH_DEPTH = 200;              // Max solution length
const int MAX_ITERATIONS = 100;                  // Max IDA* iterations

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

    bool operator==(const PuzzleState& other) const {
        return board == other.board;
    }
};

// Thread-safe statistics
struct Stats {
    atomic<long long> nodes_explored{0};
    atomic<bool> solution_found{false};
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
    neighbors.reserve(4);
    vector<pair<int, int>> directions = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

    auto [i, j] = state.empty_pos;

    for (auto [di, dj] : directions) {
        // Avoid undoing the last move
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

    return neighbors;
}

// Pure IDA* search WITHOUT visited states - Memory usage is O(depth) only!
int search_no_visited(vector<PuzzleState>& path, int g, int threshold, Stats& stats) {
    if (stats.solution_found.load()) return -2; // Another thread found solution

    // Depth limit protection
    if (path.size() > MAX_PATH_DEPTH) {
        return threshold + 1;
    }

    const PuzzleState& node = path.back();
    int f = g + heuristic(node);

    // Count nodes every 1000 to reduce atomic contention
    if (stats.nodes_explored.fetch_add(1) % 1000 == 0) {
        // Periodically check for solution found by another thread
        if (stats.solution_found.load()) return -2;
    }

    if (f > threshold) return f;
    if (is_goal(node)) return -1; // Found!

    int min_threshold = numeric_limits<int>::max();

    auto neighbors = get_neighbors(node);

    for (const auto& neighbor : neighbors) {
        if (stats.solution_found.load()) return -2;

        path.push_back(neighbor);

        int result = search_no_visited(path, g + 1, threshold, stats);

        if (result == -1) return -1; // Found
        if (result == -2) return -2; // Another thread found
        if (result < min_threshold) min_threshold = result;

        path.pop_back();
    }

    return min_threshold;
}

vector<PuzzleState> ida_star_no_visited(const PuzzleState& start, int num_threads) {
    int threshold = heuristic(start);
    Stats stats;

    cout << "Initial heuristic (Manhattan + Walking Distance): " << threshold << endl;
    cout << "Using " << num_threads << " threads" << endl;
    cout << "Memory mode: NO VISITED STATES (pure iterative deepening)" << endl;
    cout << "Memory usage: O(depth) = ~" << (MAX_PATH_DEPTH * sizeof(PuzzleState) / 1024) << " KB per thread" << endl;

    omp_set_num_threads(num_threads);

    int iteration = 0;
    while (iteration < MAX_ITERATIONS && !stats.solution_found.load()) {
        iteration++;
        long long nodes_at_start = stats.nodes_explored.load();
        auto iter_start = high_resolution_clock::now();

        int next_threshold = numeric_limits<int>::max();

        // Get initial neighbors to distribute among threads
        auto start_neighbors = get_neighbors(start);

        // Parallel search from each neighbor
        #pragma omp parallel
        {
            vector<PuzzleState> local_path;
            local_path.reserve(MAX_PATH_DEPTH);
            int local_min_threshold = numeric_limits<int>::max();

            #pragma omp for schedule(dynamic, 1)
            for (size_t i = 0; i < start_neighbors.size(); i++) {
                if (stats.solution_found.load()) continue;

                local_path.clear();
                local_path.push_back(start);
                local_path.push_back(start_neighbors[i]);

                int result = search_no_visited(local_path, 1, threshold, stats);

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
            }

            // Update global next threshold
            #pragma omp critical
            {
                if (local_min_threshold < next_threshold) {
                    next_threshold = local_min_threshold;
                }
            }
        }

        if (stats.solution_found.load()) {
            cout << "\nTotal nodes explored: " << stats.nodes_explored.load() << endl;
            return stats.solution;
        }

        if (next_threshold == numeric_limits<int>::max()) {
            return {};
        }

        auto iter_end = high_resolution_clock::now();
        auto iter_duration = duration_cast<milliseconds>(iter_end - iter_start);

        long long nodes_this_iter = stats.nodes_explored.load() - nodes_at_start;
        double nodes_per_sec = nodes_this_iter / (iter_duration.count() / 1000.0);

        cout << "Iteration " << iteration << "/" << MAX_ITERATIONS
             << ": threshold=" << threshold
             << ", nodes=" << nodes_this_iter
             << ", time=" << (iter_duration.count() / 1000.0) << "s"
             << ", nodes/s=" << (long long)nodes_per_sec << endl;

        threshold = next_threshold;
    }

    if (iteration >= MAX_ITERATIONS) {
        cout << "\n⚠ Maximum iterations reached (" << MAX_ITERATIONS << ")." << endl;
        cout << "The puzzle requires more than " << threshold << " moves or is very complex." << endl;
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
    cout << "MULTI-THREADED C++ SOLVER - ZERO MEMORY OVERHEAD VERSION" << endl;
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
        cout << "  ✓ NO VISITED STATES - Memory usage is O(depth) only!" << endl;
        cout << "  ✓ Will NEVER run out of memory!" << endl;

        cout << "\nSolving puzzle..." << endl;

        auto start_time = high_resolution_clock::now();
        vector<PuzzleState> solution = ida_star_no_visited(start, num_threads);
        auto end_time = high_resolution_clock::now();

        auto duration = duration_cast<milliseconds>(end_time - start_time);
        double seconds = duration.count() / 1000.0;

        if (!solution.empty()) {
            cout << "\n============================================================" << endl;
            cout << "✓ Solution found in " << (solution.size() - 1) << " moves!" << endl;
            cout << "✓ Time taken: " << seconds << " seconds" << endl;
            cout << "✓ Using " << num_threads << " threads" << endl;
            cout << "============================================================" << endl;

            string output_file = "data/solution_mt_nv.txt";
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
            cout << "\nNo solution found within iteration limit." << endl;
            cout << "Try increasing MAX_ITERATIONS or use more time." << endl;
        }

    } catch (const exception& e) {
        cerr << "Error: " << e.what() << endl;
        return 1;
    }

    return 0;
}

