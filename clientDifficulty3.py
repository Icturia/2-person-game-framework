import pygame
import time, json, re, random, numpy as np
from network import Network
from alphaBeta import AlphaBetaEngine
from timeManagementClient import TimeAllocator
from evaluation import Eval

pygame.font.init()

def stringToBoard(board_string, grid_size=7):
    """
    Parses a board string of the form
       "r1r1…/…/… b"
    into a NumPy array of shape (grid_size, grid_size) and the turn ("r" or "b").
    """
    try:
        # Split off the turn
        board_part, turn = board_string.strip().split()
        
        # Split into rows
        row_strs = board_part.split('/')
        if len(row_strs) != grid_size:
            raise ValueError(f"Expected {grid_size} rows, got {len(row_strs)}")
            
        board = np.zeros((grid_size, grid_size), dtype=object)
            
        for i, row in enumerate(row_strs):
            col = 0
            j = 0
            while j < len(row):
                ch = row[j]
                if ch.isdigit():
                    # parse multi-digit number => that many zeros
                    m = re.match(r'\d+', row[j:])
                    count = int(m.group(0))
                    for _ in range(count):
                        board[i, col] = "0"
                        col += 1
                    j += len(m.group(0))
                else:
                    # parse a two-character piece code
                    if j+1 >= len(row):
                        raise ValueError("Unexpected end of piece code")
                    code = row[j] + row[j+1]
                    board[i, col] = code
                    col += 1
                    j += 2
            if col != grid_size:
                raise ValueError(f"Row {i} filled {col} cols, expected {grid_size}")
            
        return board, turn
        
    except Exception as e:
        print("Error in stringToBoard:", e)
        raise
    
def moveToString(move: np.ndarray, grid_size: int) -> str:
    """
    move: array([[r0,c0],[r1,c1]])
    grid_size: board size
    returns: "A1-B2-<cap>"
    """
    def coords_to_algebraic(coord):
        r, c = coord
        file = chr(ord('A') + c)
        rank = str(grid_size - r)
        return f"{file}{rank}"

    start, end = move
    cap = abs(int(start[0]) - int(end[0])) + abs(int(start[1]) - int(end[1]))
    return f"{coords_to_algebraic(start)}-{coords_to_algebraic(end)}-{cap}"

def main():
    run = True
    clock = pygame.time.Clock()
    n = Network()
    player = int(n.getP())
    print("You are player", player)

    #Needed for clients time management
    allocator = TimeAllocator("configTime.json")
    moves_done = 0

    while run:
        clock.tick(60)
        try:
            #try to send get as a json to server over network, rest is error handling
            game = n.send(json.dumps("get"))
            if game is None:
                raise ValueError("Game data is None")
        except:
            run = False
            print("Couldn't get game")
            break

        #response is also a json, json.loads transforms into a python dictionary
        #dictionary consists of board string, a variable turn which is r or b depending whos turn it is, 
        #bothConnected which is True if both players are connected, time which is the left time and end which is False as long as the game isn't finished
        game = json.loads(game)

        #allow input just when both players are in
        if game["bothConnected"]:

            #allow to only give input, when it is your turn
            if (player == 0 and game["turn"] == "r") or (player == 1 and game["turn"] == "b"):
                #printing not necessary, game["board"] is the way to get the board string
                print("New Board: " + game["board"])
                print("New Time: " + str(game["time"]))

                # 1) Parse board
                board, turn = stringToBoard(game["board"], grid_size=7)

                # 2) Compute allocated time this move
                remaining_time = float(game["time"])
                if remaining_time <= 400:
                    evaler = Eval(turn=game["turn"], board=board, grid_size=7)
                    evaler.generate_all_moves()
                    evaler.get_possible_moves()
                    # pick one move at random
                    chosen = random.choice(evaler.valid_moves)
                    move_str = moveToString(chosen, evaler.grid_size)
                    print("Sending move:", move_str)
                    n.send(json.dumps(move_str))
                else:
                    budget_ms = allocator.allocate(remaining_time, moves_done)
                    print(f"Allocated {budget_ms:.0f} ms for move {moves_done+1}")

                    # 3) Run Alpha-Beta with that budget
                    engine = AlphaBetaEngine("configAlphaBetaWithEvolution.json", time_ms=budget_ms)
                    best_move = engine.search(board, turn)

                    # 4) Convert & send
                    move_str = moveToString(best_move, grid_size=7)
                    print("Sending move:", move_str)
                    n.send(json.dumps(move_str))

                # 5) Count this move
                moves_done += 1

while True:
    main()