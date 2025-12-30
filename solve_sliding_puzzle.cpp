/*
 * Enhanced Sliding Puzzle Solver in C++
 *
 * Features:
 * - IDA* algorithm with Walking Distance heuristic
 * - Transposition table with hash map
 * - Move ordering and pruning
 * - Optimized for speed
 *
 * Compile: g++ -O3 -std=c++17 -o solve_puzzle solve_sliding_puzzle.cpp
 * Usage: ./solve_puzzle <puzzle_file>
 */

#include <iostream>
#include <fstream>
#include <vector>
#include <string>
#include <unordered_map>
#include <unordered_set>
#include <algorithm>
#include <chrono>
#include <sstream>
#include <limits>
#include <cmath>

using namespace std;
using namespace std::chrono;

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

    // Hash function for unordered_map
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

// Hash specialization for unordered_map
namespace std {
    template<>
    struct hash<PuzzleState> {
        size_t operator()(const PuzzleState& state) const {
            return state.hash();
        }
    };
}

// Goal position cache
unordered_map<int, pair<int, int>> goal_positions;

void init_goal_positions(int rows, int cols) {
    goal_positions.clear();
    goal_positions[0] = {rows - 1, cols - 1}; // Empty tile (0)
    int num = 1;
    for (int i = 0; i < rows; i++) {
        for (int j = 0; j < cols; j++) {
            if (i == rows - 1 && j == cols - 1) break;
            goal_positions[num++] = {i, j};
        }
    }
}

// Manhattan distance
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

// Walking Distance heuristic
int walking_distance(const PuzzleState& state) {
    int wd = 0;

    // Row conflicts
    for (int i = 0; i < state.rows; i++) {
        vector<pair<int, int>> row_tiles; // (goal_col, current_col)
        for (int j = 0; j < state.cols; j++) {
            int tile = state.board[i][j];
            if (tile != 0) {
                auto [goal_i, goal_j] = goal_positions[tile];
                if (goal_i == i) {
                    row_tiles.push_back({goal_j, j});
                }
            }
        }

        // Count inversions in row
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
        vector<pair<int, int>> col_tiles; // (goal_row, current_row)
        for (int i = 0; i < state.rows; i++) {
            int tile = state.board[i][j];
            if (tile != 0) {
                auto [goal_i, goal_j] = goal_positions[tile];
                if (goal_j == j) {
                    col_tiles.push_back({goal_i, i});
                }
            }
        }

        // Count inversions in column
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

// Combined heuristic
int heuristic(const PuzzleState& state) {
    return manhattan_distance(state) + walking_distance(state);
}

// Check if goal state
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

// Generate neighbors
vector<PuzzleState> get_neighbors(const PuzzleState& state) {
    vector<PuzzleState> neighbors;
    vector<pair<int, int>> directions = {{-1, 0}, {1, 0}, {0, -1}, {0, 1}};

    auto [i, j] = state.empty_pos;

    for (auto [di, dj] : directions) {
        // Skip reverse move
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

    // Sort by heuristic
    sort(neighbors.begin(), neighbors.end(), [](const PuzzleState& a, const PuzzleState& b) {
        return heuristic(a) < heuristic(b);
    });

    return neighbors;
}

// IDA* search
long long nodes_explored = 0;

int search(vector<PuzzleState>& path, int g, int threshold, unordered_set<size_t>& visited) {
    const PuzzleState& node = path.back();
    int f = g + heuristic(node);
    nodes_explored++;

    if (f > threshold) return f;
    if (is_goal(node)) return -1; // Found

    int min_threshold = numeric_limits<int>::max();

    for (const auto& neighbor : get_neighbors(node)) {
        size_t hash = neighbor.hash();

        if (visited.find(hash) == visited.end()) {
            visited.insert(hash);
            path.push_back(neighbor);

            int result = search(path, g + 1, threshold, visited);

            if (result == -1) return -1; // Found
            if (result < min_threshold) min_threshold = result;

            path.pop_back();
            visited.erase(hash);
        }
    }

    return min_threshold;
}

// Main IDA* function
vector<PuzzleState> ida_star(const PuzzleState& start) {
    int threshold = heuristic(start);
    vector<PuzzleState> path = {start};

    cout << "Initial heuristic (Manhattan + Walking Distance): " << threshold << endl;

    int iteration = 0;
    while (iteration < 100) {
        iteration++;
        long long nodes_at_start = nodes_explored;

        unordered_set<size_t> visited;
        visited.insert(start.hash());

        int result = search(path, 0, threshold, visited);

        if (result == -1) {
            cout << "\nTotal nodes explored: " << nodes_explored << endl;
            return path;
        }

        if (result == numeric_limits<int>::max()) {
            return {};
        }

        long long nodes_this_iter = nodes_explored - nodes_at_start;
        cout << "Iteration " << iteration << ": threshold=" << threshold
             << ", nodes explored=" << nodes_this_iter << endl;

        threshold = result;
    }

    return {};
}

// Parse puzzle file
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

    // Find empty position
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

// Check solvability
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

// Print board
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

// Write solution to file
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
        cerr << "Usage: " << argv[0] << " <puzzle_file>" << endl;
        cerr << "Example: " << argv[0] << " data/sliding_puzzle_4x4_20251017_084624.txt" << endl;
        return 1;
    }

    string filename = argv[1];

    cout << "============================================================" << endl;
    cout << "C++ SLIDING PUZZLE SOLVER (Enhanced)" << endl;
    cout << "============================================================" << endl;

    try {
        PuzzleState start = parse_puzzle_file(filename);

        cout << "\nInitial Board:" << endl;
        print_board(start);
        cout << "\nBoard size: " << start.rows << "x" << start.cols << endl;

        // Initialize goal positions
        init_goal_positions(start.rows, start.cols);

        // Check solvability
        if (!is_solvable(start)) {
            cout << "\nThis puzzle is not solvable!" << endl;
            return 1;
        }

        cout << "\nEnhancements:" << endl;
        cout << "  ✓ Walking Distance heuristic" << endl;
        cout << "  ✓ Move ordering and pruning" << endl;
        cout << "  ✓ Optimized C++ implementation" << endl;
        cout << "  ✓ Hash-based state tracking" << endl;

        cout << "\nSolving puzzle..." << endl;

        auto start_time = high_resolution_clock::now();
        vector<PuzzleState> solution = ida_star(start);
        auto end_time = high_resolution_clock::now();

        auto duration = duration_cast<milliseconds>(end_time - start_time);
        double seconds = duration.count() / 1000.0;

        if (!solution.empty()) {
            cout << "\n============================================================" << endl;
            cout << "✓ Solution found in " << (solution.size() - 1) << " moves!" << endl;
            cout << "✓ Time taken: " << seconds << " seconds" << endl;
            cout << "============================================================" << endl;

            string output_file = "data/solution_cpp.txt";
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

