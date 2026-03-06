from board import Board, SIZE
from ai import Solver
import math
import time

RUNS = 5



class Test:
    def __init__(self, weights2 = [48, 57]):
        self.weights = weights2
        self.ai = Solver(self.weights)
        self.data_table = []
        self.start = time.process_time()
        self.run()
    
    #board as list
    def score(self, board):
        total = 0
        for x in board:
            if x == 0:
                continue
            total += (int(math.log(x, 2)-1))*x
        return total
    
    def run(self):
        print("fuck")
        self.results = []
        for i in range(RUNS):
            board = Board()
            board.add_new_tile()
            board.add_new_tile()
            moves = 0
            while not board.dead:
                board.move(self.ai.next_move(board))
                self.update_data_table(board)
                moves += 1
            print("dead")
        self.print_data("results.txt")
        #     self.results.append(self.score(board.list))
        # sorted2 = sorted(self.results)
        # self.results2 = sorted2[RUNS//2]
    
    def __repr__(self):
        return f"{self.results2}"
        
    def update_data_table(self, board):
        self.end = time.process_time()
        self.data_table.append(f"{board.zero_count}, {self.weights[0]}, {self.weights[1]}, {self.end-self.start}\n")
        self.start = time.process_time()


# def timing_table(f, batch_range, inner_reps, outer_reps):
#     results = []
#     for _ in range(outer_reps):
#         for k in batch_range:
#             start = time.process_time()
#             for _ in range(inner_reps):
#                 f(k)
#             end = time.process_time()
#             results.append((k, end-start))
#     return results

    def print_data(self, filename):
        # inner_reps = 10000
        # table = timing_table(, range(1, 1000), inner_reps, 1)
        with open(filename, "w") as f:
            print('zero_space, weight 1, weight 2, time', file=f)
            printout = "".join(self.data_table)
                # print(f'"fib-nocache", {n}, {inner_reps}, {t}', file=f)
            print(printout, file=f)