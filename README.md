# Path-Finding-Algorithm-Visualizer

1. Introduction

Following algorithms are implemented:
- BFS (Breadth-First Search)
- DFS (Depth-First Search)
- UCS (Uniform Cost Search)
- A* with Manhattan heuristic
- A* with Euclidean heuristic

2. Implementation Overview
The implementation consists of three main Python files:
1. data_structures: Implementations of Stack, Queue, and Priority Queue
2. algorithms:  All five pathfinding algorithms
3. gui : Tkinte graphical interface

Manual Data Structures:
- Stack implemented using array with top pointer
- Queue implemented using circular array with front/rear pointers
- Priority Queue implemented using binary min-heap

3. Algorithm Explanations

 BFS:
- Uses queue
- Explores level by level
- Guarantees shortest path in number of steps
- Time Complexity: O(V + E)
- Space Complexity: O(V)

DFS:
- Uses stack
- Explores deeply before backtracking
- Does not guarantee shortest path
- Time Complexity: O(V + E)
- Space Complexity: O(V)

 UCS :
- Uses priority queue
- Expands lowest cumulative cost first
- Guarantees least-cost path
- Time Complexity: O(E log V)
- Space Complexity: O(V)

A*(Manhattan)
Heuristic:
h(n) = |row - goal_row| + |col - goal_col|
- Time Complexity: O(E log V)
- Space Complexity: O(V)

A* (Euclidean):
Heuristic:
h(n) = sqrt((row - goal_row)^2 + (col - goal_col)^2)
- Time Complexity: O(E log V)
- Space Complexity: O(V)

4. Complexity Analysis
BFS: O(V + E)
DFS: O(V + E)
UCS: O(E log V)
A*: O(E log V)
Space for all: O(V)

