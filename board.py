import random
SIZE = 4

SNAKE = [
    16, 15, 14, 13,
    9, 10, 11, 12,
    8, 7, 6, 5,
    1, 2, 3, 4]

class Board:
    def __init__(self, list1=[]):
        if len(list1) == 0:
            self.list = [0] * SIZE**2 
        else:
            self.list = list1
        self.update()
        self.heuristic = 0
        self.dead = False
    
    def hash(self):
        return hash(tuple(self.board))
    
    def replace(self, newlist):
        self.list = newlist
        self.get_top3()
    
    def get_top3(self):
        flat_list = sorted(self.list, reverse=True)
        self.top_3 = flat_list[:3]
        
    def find_empty(self):
        self.zero_count = self.list.count(0)
    
    def find_snake(self):
        total = 0
        for i in range(SIZE*SIZE):
            total += SNAKE[i]*self.list[i]
        self.snake = total
    
    def update(self):
        self.get_top3()
        self.find_empty()
        self.find_snake()
        
    # goes "left"
    def slide_and_merge(self, row):
        # Remove zeros
        nums = [n for n in row if n != 0]
        new_row = []
        skip = False
        for i in range(len(nums)):
            if skip:
                skip = False
                continue
            if i + 1 < len(nums) and nums[i] == nums[i+1]:
                new_row.append(nums[i] * 2)
                skip = True
            else:
                new_row.append(nums[i])
        # Pad with zeros
        return new_row + [0] * (SIZE - len(new_row))

    def move(self, direction):
        old_board = self.list[:]
        
        for i in range(SIZE):
            if direction == "LEFT":
                idx = range(i * SIZE, (i + 1) * SIZE)
            elif direction == "RIGHT":
                idx = range((i + 1) * SIZE - 1, i * SIZE - 1, -1)
            elif direction == "UP":
                idx = range(i, SIZE * SIZE, SIZE)
            elif direction == "DOWN":
                idx = range((SIZE - 1) * SIZE + i, i - 1, -SIZE)
            
            # Extract slice using the calculated indices
            current_slice = [self.list[k] for k in idx]
            merged_slice = self.slide_and_merge(current_slice)
            
            # Put the merged values back into the board
            for k, board_index in enumerate(idx):
                self.list[board_index] = merged_slice[k]

        if self.list != old_board:
            self.attempt_success = 1
            self.add_new_tile()
            self.update()
            if self.zero_count == 0:
                self.dead = True
        else:
            self.attempt_success = 0
    
    def allowed_moves(self):       
        #coded for going right    
        def test_move(current_slice):
            for i in range(len(current_slice) - 1):
                if current_slice[i] != 0 and current_slice[i+1] == 0:
                    return True
                if current_slice[i] != 0 and current_slice[i] == current_slice[i+1]:
                    return True
            return False
            
        possible = []
        # Right
        allowed = False
        for i in range(SIZE):
            idx = range(i*SIZE, (i+1)*SIZE)
            current_slice = [self.list[k] for k in idx]
            allowed |= test_move(current_slice)
        if allowed:
            possible.append("RIGHT")
        # LEFT
        allowed = False
        for i in range(SIZE):
            idx = range((i+1)*SIZE-1, i*SIZE-1, -1)
            current_slice = [self.list[k] for k in idx]
            allowed |= test_move(current_slice)
        if allowed:
            possible.append("LEFT")
        # UP
        allowed = False
        for i in range(SIZE):
            idx = range((SIZE - 1) * SIZE + i, i - SIZE, -SIZE)
            current_slice = [self.list[k] for k in idx]
            allowed |= test_move(current_slice)
        if allowed:
            possible.append("UP")
        # DOWN
        allowed = False
        for i in range(SIZE):
            idx = range((SIZE - 1) * SIZE + i, i - 1, -SIZE)
            idx = range(i, SIZE * SIZE, SIZE)
            current_slice = [self.list[k] for k in idx]
            allowed |= test_move(current_slice)
        if allowed:
            possible.append("DOWN")
            
        
        return possible
        
    def add_new_tile(self):
        empty_cells = [i for i in range(SIZE*SIZE) if self.list[i] == 0]
        if empty_cells:
            i = random.choice(empty_cells)
            self.list[i] = 2 if random.random() < 0.9 else 4