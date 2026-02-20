
from data_structures import Stack, Queue, PriorityQueue

class PathfindingAlgorithms:    
    def __init__(self, grid, start, goal):
        
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0
        self.start = start
        self.goal = goal
        self.visited_order = []  
    
    def get_neighbors(self, row, col):
       
        neighbors = []
        
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        
        for dr, dc in directions:
            new_row = row + dr
            new_col = col + dc
            
            if 0 <= new_row < self.rows and 0 <= new_col < self.cols:
                if self.grid[new_row][new_col] != 1:

                    new_neighbors = [None] * (len(neighbors) + 1)

                    for i in range(len(neighbors)):
                        new_neighbors[i] = neighbors[i]

                    new_neighbors[len(neighbors)] = (new_row, new_col)
                    neighbors = new_neighbors
        
        return neighbors
    
    def reconstruct_path(self, parent_map):
        
        if self.goal not in parent_map:
            return []  
        
        path = []
        current = self.goal
        
        while current is not None:

            new_path = [None] * (len(path) + 1)
            new_path[0] = current

            for i in range(len(path)):
                new_path[i + 1] = path[i]

            path = new_path
            current = parent_map.get(current)
        
        return path
    
    def bfs(self):
        self.visited_order = []

        queue = Queue()
        visited = {}  
        parent = {}  #a records of the parent so we can tack the path efficient;y
        
        queue.enqueue(self.start)
        visited[self.start] = True
        parent[self.start] = None
        
        while not queue.is_empty():
            current = queue.dequeue()

            copy_visited = [None] * (len(self.visited_order) + 1) #cpoing into the visited array and add the next new element

            for i in range(len(self.visited_order)):
                copy_visited[i] = self.visited_order[i]

            copy_visited[len(self.visited_order)] = current
            self.visited_order = copy_visited
            
            if current == self.goal:
                path = self.reconstruct_path(parent)
                return path, self.visited_order
            
            neighbors = self.get_neighbors(current[0], current[1])
            for neighbor in neighbors:

                if neighbor not in visited:
                    visited[neighbor] = True

                    parent[neighbor] = current
                    queue.enqueue(neighbor)
        
        return [], self.visited_order
    
    def dfs(self):
        self.visited_order = []
 
        stack = Stack()
        visited = {}  
        parent = {}  #a records of the parent so we can tack the path efficient;y
        

        stack.push(self.start)
        parent[self.start] = None
        
        while not stack.is_empty():
            current = stack.pop()
            if current in visited:
                continue
            
            visited[current] = True

            copy_visited = [None] * (len(self.visited_order) + 1) #cpoing into the visited array and add the next new element

            for i in range(len(self.visited_order)):
                copy_visited[i] = self.visited_order[i]

            copy_visited[len(self.visited_order)] = current
            self.visited_order = copy_visited
            
            if current == self.goal:  #found the goal then return the path and visited array
                path = self.reconstruct_path(parent)
                return path, self.visited_order
            
            neighbors = self.get_neighbors(current[0], current[1])

            reversed_neighbors = [None] * len(neighbors) #as it as lifo beharvoir so revrse it so last gets at first 
            for i in range(len(neighbors)):
                reversed_neighbors[len(neighbors) - 1 - i] = neighbors[i]
            
            for neighbor in reversed_neighbors:
                if neighbor not in visited:
                    if neighbor not in parent:
                        parent[neighbor] = current
                    stack.push(neighbor)
        
        return [], self.visited_order
    
    def ucs(self):
       
        import random

        self.visited_order = []

        graph = {}    #making a graph from the grid as it operates on a graph not 2d grid

        for i in range(self.rows):
            for j in range(self.cols):

                if self.grid[i][j] == 1:
                    continue  #cell is already blocked so just skip ti
                node = (i, j)

                raw_nbrs = self.get_neighbors(i, j)
                edges = []
                for nbr in raw_nbrs:
                    base_cost = 1
                    status = "yes" if random.random() < 0.3 else "no"

                    new_edges = [None] * (len(edges) + 1)
                    for k in range(len(edges)):
                        new_edges[k] = edges[k]
                    new_edges[len(edges)] = (nbr, base_cost, status)
                    edges = new_edges
                graph[node] = edges

        pq = PriorityQueue()
        visited = {}   

        pq.push(0, (0, [self.start], self.start))

        while not pq.is_empty():
            item = pq.pop()                  
            current_cost, path, current_node = item

            if current_node in visited:
                continue

            visited[current_node] = True


            copy_visited = [None] * (len(self.visited_order) + 1) #adding the item to the visited like coping the already appended items and just ading a new one t the end
            for i in range(len(self.visited_order)):
                copy_visited[i] = self.visited_order[i]

            copy_visited[len(self.visited_order)] = current_node
            self.visited_order = copy_visited

            if current_node == self.goal:
                return path, self.visited_order, current_cost

            for child, base_cost, construction_status in graph.get(current_node, []):
                if child not in visited:
                    add_cost = 0

                    if construction_status == "yes":
                        add_cost = random.randint(0, 3)

                    new_cost = current_cost + base_cost + add_cost

                    new_path = path + [child]      
                    
                    pq.push(new_cost, (new_cost, new_path, child))

        return [], self.visited_order, 0
    

    def manhattan_distance(self, pos1, pos2):
        
        return abs(pos1[0] - pos2[0]) + abs(pos1[1] - pos2[1])
    
    def euclidean_distance(self, pos1, pos2):
      
        dr = pos1[0] - pos2[0]
        dc = pos1[1] - pos2[1]
        return (dr * dr + dc * dc) ** 0.5
    
    def astar(self, heuristic_type='manhattan'):
        
        self.visited_order = []
        
        if heuristic_type == 'manhattan':
            heuristic = self.manhattan_distance
        else: 
            heuristic = self.euclidean_distance
        
        
        pq = PriorityQueue()
        g_score = {}  # actual cost
        f_score = {}  # some of actual and heuristsic
        parent = {}  #used for tracking path
        closed_set = {}
        
        g_score[self.start] = 0

        h_start = heuristic(self.start, self.goal)
        f_score[self.start] = h_start

        pq.push((f_score[self.start], g_score[self.start]), self.start) 
        parent[self.start] = None
        
        while not pq.is_empty():
            current = pq.pop()
            
            if current in closed_set:
                continue
            
            closed_set[current] = True

            copy_visited = [None] * (len(self.visited_order) + 1)
            for i in range(len(self.visited_order)):
                copy_visited[i] = self.visited_order[i]

            copy_visited[len(self.visited_order)] = current
            self.visited_order = copy_visited
            
            if current == self.goal:
                path = self.reconstruct_path(parent)
                return path, self.visited_order, g_score[current]
            
            neighbors = self.get_neighbors(current[0], current[1])
            for neighbor in neighbors:

                if neighbor in closed_set:
                    continue
                
                tentative_g = g_score[current] + 1
                
                if neighbor not in g_score or tentative_g < g_score[neighbor]:
                    parent[neighbor] = current
                    g_score[neighbor] = tentative_g

                    h = heuristic(neighbor, self.goal)
                    f_score[neighbor] = tentative_g + h

                    pq.push((f_score[neighbor], g_score[neighbor]), neighbor)
        
        return [], self.visited_order, 0
