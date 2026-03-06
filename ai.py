from board import Board, SIZE
import random
import struct

SIZE2 = SIZE*SIZE
    
Directions = ["LEFT", "RIGHT", "UP", "DOWN"]

def add_new_tile(board):
    empty_cells = [i for i in range(SIZE*SIZE) if board[i] == 0]
    if empty_cells:
        i = random.choice(empty_cells)
        board[i] = 2 if random.random() < 0.9 else 4
            
def hash2(arr):
    """
    Converts a list of 16 tile values [2, 4, 8, 0...] 
    into a single 64-bit integer of exponents [1, 2, 3, 0...].
    """
    board_hash = 0
    for i, val in enumerate(arr):
        # Convert value to exponent (e.g., 1024 -> 10)
        # 0 remains 0
        exponent = val.bit_length() - 1 if val > 0 else 0
        
        # Shift into position: Tile 0 is highest bits, Tile 15 is lowest
        shift = (SIZE2-1 - i) * SIZE
        board_hash |= (exponent << shift)
    return board_hash

def unhash(board_hash):
    arr = []
    for i in range(SIZE2):
        shift = (SIZE2-1 - i) * SIZE
        exponent = (board_hash >> shift) & 0xF
        arr.append(2**exponent if exponent > 0 else 0)
    return arr

def get_tile(board_hash, index):
    shift = (SIZE2-1 - index) * SIZE
    return (board_hash >> shift) & 0xF

def set_tile(val, index):
    return val << ((SIZE2-1 - index) * SIZE)

row_lookup = {}
def precompute_rows():
    for i in range(0xFFFF):
        # 1. Extract exponents (same as your logic, fixed the 'i' variable conflict)
        # Each j is a tile's position, we pull 4 bits at a time
        exponents = [(i >> (4 * j)) & 0xF for j in reversed(range(4))]
        
        # 2. Filter and Merge
        nums = [e for e in exponents if e != 0]
        new_row_list = []
        skip = False
        
        for j in range(len(nums)):
            if skip:
                skip = False
                continue
            if j + 1 < len(nums) and nums[j] == nums[j+1]:
                # Cap at 15 so it stays within 4 bits
                new_row_list.append(min(nums[j] + 1, 15)) 
                skip = True
            else:
                new_row_list.append(nums[j])
                
        # Pad with 0s
        while len(new_row_list) < 4:
            new_row_list.append(0)
                    
        # 3. CONVERT LIST TO HASH (The "Hashed Representation")
        # We pack the 4 values back into a single 16-bit integer
        hashed_result = 0
        for val in new_row_list:
            hashed_result = (hashed_result << 4) | val
        
        row_lookup[i] = hashed_result

def move_hash(board_hash, direction):
    new_hash = 0
    
    if direction == "LEFT":
        # Extract each 16-bit row, look it up, and shift it back
        for i in range(SIZE):
            row = (board_hash >> (i * 16)) & 0xFFFF
            new_hash |= (row_lookup[row] << (i * 16))
            
    elif direction == "RIGHT":
        for i in range(SIZE):
            row = (board_hash >> (i * 16)) & 0xFFFF
            # Reverse bits of row, lookup, and reverse back
            rev_row = reverse_row(row)
            new_hash |= (reverse_row(row_lookup[rev_row]) << (i * 16))
            
    elif direction in ("UP", "DOWN"):
        # For vertical, it's fastest to transpose the board, 
        # move it LEFT/RIGHT, and transpose back.
        transposed = transpose(board_hash)
        moved = move_hash(transposed, "LEFT" if direction == "UP" else "RIGHT")
        new_hash = transpose(moved)
        
    return new_hash

def reverse_row(row):
    """Reverses the four 4-bit chunks in a 16-bit row."""
    return ((row & 0x000F) << 12) | ((row & 0x00F0) << 4) | \
           ((row & 0x0F00) >> 4)  | ((row & 0xF000) >> 12)

def transpose(board):
    """Swaps rows and columns using bitwise operations (Magic!)."""
    # This is a bit-level transpose for a 4x4 4-bit grid
    a1 = board & 0xF0F00F0F0F0F0F0F # Masking is complex for 64-bit; 
    # simpler version for clarity:
    res = 0
    for r in range(4):
        for c in range(4):
            tile = (board >> ((3-r)*16 + (3-c)*4)) & 0xF
            res |= (tile << ((3-c)*16 + (3-r)*4))
    return res

def allowed_moves_hash(board_hash):
    moves = []
    next_board = move_hash(board_hash, "LEFT")
    if next_board != board_hash:
        moves.append("LEFT")
    next_board = move_hash(board_hash, "RIGHT")
    if next_board != board_hash:
        moves.append("RIGHT")
    next_board = move_hash(board_hash, "UP")
    if next_board != board_hash:
        moves.append("UP")
    next_board = move_hash(board_hash, "DOWN")
    if next_board != board_hash:
        moves.append("DOWN")
    return moves

def hash_generate_squares(board_hash):
    p = []
    shift = (SIZE2) * SIZE
    for i in range(SIZE2):
        shift -= SIZE
        current = (board_hash >> shift) & 0xF
        if current != 0:
            continue
        if ((board_hash >> shift) & 0xF):
            continue
        p.append((0.10, board_hash | (2 << shift)))
        p.append((0.90, board_hash | (1 << shift)))
    return p

# sampling version
def hash_generate_squares2(board_hash):
    # 1. Create a mask of all non-zero tiles
    # This magic constant checks every 4-bit chunk for non-zero values
    # It essentially collapses the board into 16 bits where '0' means empty
    empty_mask = 0
    for i in range(SIZE2):
        if not ((board_hash >> (i * 4)) & 0xF):
            empty_mask |= (1 << i)

    # 2. Get the indices of the empty squares from the mask
    empty_indices = [i for i in range(SIZE2) if (empty_mask & (1 << i))]

    if not empty_indices:
        return []

    # 3. Fast sampling
    sample_size = min(len(empty_indices), 4)
    # random.sample is faster than manual shuffling for small counts
    selected_indices = random.sample(empty_indices, sample_size)

    p = []
    for i in selected_indices:
        shift = i * 4 
        # Pre-calculating the bitwise OR is faster than re-shifting every time
        p.append((0.10, board_hash | (2 << shift))) # Spawn 4 (exp 2)
        p.append((0.90, board_hash | (1 << shift))) # Spawn 2 (exp 1)
        
    return p

def hash_zero_count(board_hash):
    count = 0
    shift = (SIZE2) * SIZE
    for i in range(SIZE2):
        shift -= SIZE
        exponent = (board_hash >> shift) & 0xF
        if not exponent:
            count += 1
    return count
    
SNAKE_PATTERN = [
    16, 15, 14, 13,
    9, 10, 11, 12,
    8, 7, 6, 5,
    1, 2, 3, 4]

class Solver:
    def __init__(self, weights2=[7, 1]):
        self.p = []
        self.weights = weights2
        self.cache = {}
        precompute_rows()
        
    def get_score(self, board_hash):
        """Fast lookup with manual caching."""
        if board_hash in self.cache:
            return self.cache[board_hash]
        
        # Calculate if not in cache
        score = self.calculate_heuristic(board_hash)
        self.cache[board_hash] = score
        return score

    # for now, only hash within a single move
    def next_move(self, board):
        current_board = hash2(board.list)
        moves = allowed_moves_hash(current_board)
        if not len(moves):
            return "LEFT"
        p = []
        best = moves[0]
        highest = 0
        for move in moves:
            zero_count = hash_zero_count(current_board)
            current = self.lookahead(current_board, move, 2)
            # if zero_count <= 2:
            #     current = self.lookahead(current_board, move, 3)
            # elif zero_count <= 6:
            #     current = self.lookahead(current_board, move, 2)
            # else:
            #     current = self.lookahead(current_board, move, 1)
            if current > highest:
                highest = current
                best = move
        return best
    
    def calculate_heuristic(self, board_hash):
        snake_val = 0
        zero_count = 0
        total_sum = 0
        
        shift = (SIZE2) * SIZE
        for i in range(SIZE2):
            shift -= SIZE
            exponent = (board_hash >> shift) & 0xF
            
            if not exponent:
                zero_count += 1
            else:
                val = 1 << exponent
                total_sum += val
                snake_val += val * SNAKE_PATTERN[i]
                
        return (zero_count * total_sum * self.weights[0]) + (snake_val * self.weights[1])
    
    # could be median(would require reworking lookahead) or mean
    def avg(self, futures):
        return sum(futures)/len(futures)

    def find_possible(self, move, board_hash):
        next_state = move_hash(board_hash, move)
        p = hash_generate_squares(next_state)
        return p
            
    def lookahead(self, board_hash, move, depth):
        p = self.find_possible(move, board_hash)
        if len(p) == 0:
            return 0
        futures = []
        for (prob, board) in p:
            if depth == 0:
                futures.append(prob*self.get_score(board))
                continue
            moves = allowed_moves_hash(board)
            if len(moves) == 0:
                continue
            p2 = []
            for move2 in moves:
                p2.append(prob*self.lookahead(board, move2, depth-1))
            futures.append(self.avg(p2))
        if len(futures) == 0:
            return 0
        return self.avg(futures)*2