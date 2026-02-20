
class Stack:
    
    def __init__(self, max_size=10000):

        self.array = [None] * max_size
        self.top = -1 
        self.max_size = max_size
    
    def is_empty(self):
        return self.top == -1
    
    def is_full(self):
        return self.top == self.max_size - 1
    
    def push(self, item):

        if self.is_full():

            self._resize()
        self.top += 1
        self.array[self.top] = item
    
    def pop(self):
        if self.is_empty():
            return None
        item = self.array[self.top]

        self.array[self.top] = None  
        self.top -= 1
        return item
    
    def peek(self):
        if self.is_empty():
            return None
        return self.array[self.top]
    
    def size(self):
        return self.top + 1
    
    def _resize(self):
        new_size = self.max_size * 2
        new_array = [None] * new_size

        for i in range(self.max_size):
            new_array[i] = self.array[i]

        self.array = new_array
        self.max_size = new_size


class Queue:
    
    def __init__(self, max_size=10000):

        self.array = [None] * max_size
        self.front = 0  
        self.rear = -1  
        self.count = 0  
        self.max_size = max_size
    
    def is_empty(self):
        return self.count == 0
    
    def is_full(self):
        return self.count == self.max_size
    
    def enqueue(self, item):
        if self.is_full():
            self._resize()

        self.rear = (self.rear + 1) % self.max_size
        self.array[self.rear] = item
        self.count += 1
    
    def dequeue(self):
        if self.is_empty():
            return None
        item = self.array[self.front]
        self.array[self.front] = None 

        self.front = (self.front + 1) % self.max_size
        self.count -= 1
        return item
    
    def peek(self):
        if self.is_empty():
            return None
        return self.array[self.front]
    
    def size(self):
        return self.count
    
    def _resize(self):
        new_size = self.max_size * 2
        new_array = [None] * new_size

        j = 0
        for i in range(self.count):
            index = (self.front + i) % self.max_size
            new_array[j] = self.array[index]
            j += 1
        self.array = new_array
        self.front = 0

        self.rear = self.count - 1
        self.max_size = new_size


class PriorityQueue:
   
    def __init__(self, max_size=10000):
        self.heap = [None] * (max_size + 1)
        self.size_count = 0
        self.max_size = max_size
    
    def is_empty(self):
        return self.size_count == 0
    
    def is_full(self):
        return self.size_count == self.max_size
    
    def push(self, priority, item):
        if self.is_full():
            self._resize()
        
        self.size_count += 1
        self.heap[self.size_count] = (priority, item)

        self._bubble_up(self.size_count)
    
    def pop(self):

        if self.is_empty():
            return None
        
        min_item = self.heap[1]
        self.heap[1] = self.heap[self.size_count]

        self.heap[self.size_count] = None
        self.size_count -= 1
        
        if self.size_count > 0:
            self._bubble_down(1)
        
        return min_item[1]  
    
    def peek(self):
        if self.is_empty():
            return None
        return self.heap[1][1]
    
    def size(self):
        return self.size_count
    
    def _bubble_up(self, index):
        parent = index // 2

        if index > 1 and self.heap[index][0] < self.heap[parent][0]:
            temp = self.heap[index]
            self.heap[index] = self.heap[parent]

            self.heap[parent] = temp
            self._bubble_up(parent)
    
    def _bubble_down(self, index):
        left = 2 * index
        right = 2 * index + 1
        smallest = index
        
        
        if left <= self.size_count and self.heap[left][0] < self.heap[smallest][0]:
            smallest = left

        if right <= self.size_count and self.heap[right][0] < self.heap[smallest][0]:
            smallest = right
        
        if smallest != index:
            temp = self.heap[index]
            self.heap[index] = self.heap[smallest]

            self.heap[smallest] = temp
            self._bubble_down(smallest)
    
    def _resize(self):
        new_size = self.max_size * 2
        new_heap = [None] * (new_size + 1)

        for i in range(self.size_count + 1):
            new_heap[i] = self.heap[i]
        self.heap = new_heap
        self.max_size = new_size
