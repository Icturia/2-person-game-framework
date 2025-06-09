import numpy as np
from collections import Counter

class Game:
    """
    Represents the core game state and logic.
    Supports:
    - Board representation as a FEN-like string
    - Move parsing and validation
    - Game state management including win detection and turn changes
    """

    def __init__(self,
                 turn: str = "r",
                 oldBoard: np.ndarray = None,
                 boardString: str = None,
                 move: np.ndarray = None,
                 valid: bool = True,
                 valueError: bool = False,
                 win=None,
                 p1Connected: bool = False,
                 p2Connected: bool = False,
                 id=None,
                 ready: bool = False,
                 positionHistory: list = None):
        # 1) Basic game state
        self.turn = turn
        self.oldBoard = oldBoard.copy() if oldBoard is not None else self.init_default_board()
        self.move = move if move is not None else np.array([[2, 3], [3, 3]])

        # 2) Status tracking
        self.valid = valid
        self.valueError = valueError
        self.win = win
        self.p1Connected = p1Connected
        self.p2Connected = p2Connected
        self.id = id
        self.ready = ready

        # 3) Board string and position history
        self.boardString = boardString if boardString is not None else self.boardToString()
        self.positionHistory = list(positionHistory) if positionHistory is not None else []
        self.record_position()

    def init_default_board(self):
        """Default board setup as numpy array."""
        return np.array([
            ["r1","r1","0","RG","0","r1","r1"],
            ["0","0","r1","0","r1","0","0"],
            ["0","0","0","r1","0","0","0"],
            ["0","0","0","0","0","0","0"],
            ["0","0","0","b1","0","0","0"],
            ["0","0","b1","0","b1","0","0"],
            ["b1","b1","0","BG","0","b1","b1"]
        ], dtype=object)

    def clone(self):
        """Clone the game state, excluding move-specific data."""
        return Game(
            turn=self.turn,
            oldBoard=self.oldBoard.copy(),
            valid=self.valid,
            valueError=self.valueError,
            win=self.win,
            p1Connected=self.p1Connected,
            p2Connected=self.p2Connected,
            id=self.id,
            ready=self.ready,
            positionHistory=self.positionHistory.copy()
        )

    def bothConnected(self):
        return self.p1Connected and self.p2Connected

    def connectP1(self):
        self.p1Connected = True

    def connectP2(self):
        self.p2Connected = True

    def playTurn(self, player, move_str):
        """
        Applies a move string for the given player if it's their turn.
        Validates and executes the move.
        Adapt for you needs.
        """
        try:
            if (player == 0 and self.turn != "r") or (player == 1 and self.turn != "b"):
                print(f"Player {player} attempted to play out of turn.")
                self.win = "b" if self.turn == "r" else "r"
                return

            self.parseMoveString(move_str)
            if self.validMove():
                self.doMove()
                self.boardToString()
            else:
                print("Move was invalid.")

        except Exception as e:
            print(f"Error in playTurn: {e}")
            import traceback
            traceback.print_exc()
            raise

    def validMove(self):
        """
        Validates the current move.
        This is a simplified placeholder for your game’s move validation logic.
        """
        # For demonstration, assume all moves are valid by default.
        # TODO: Implement real game logic here.
        self.valid = True
        return True

    def doMove(self):
        """
        Executes the move on the board.
        Make all neccessary modifications to your board.
        """
        #TODO: Aplly board changes
        start_row, start_col = self.move[0]
        end_row, end_col = self.move[1]
        moving_piece = self.oldBoard[start_row, start_col]
        self.oldBoard[start_row, start_col] = "0"
        self.oldBoard[end_row, end_col] = moving_piece
        self.changeTurns()
        self.record_position()

    def changeTurns(self):
        """Switches the active player."""
        self.turn = "b" if self.turn == "r" else "r"

    def record_position(self):
        """Records the current position to detect repetition draws."""
        self.positionHistory.append(self.boardToString())

    def determinateWinner(self):
        """
        Checks for win conditions or repetition draw.
        """
        if Counter(self.positionHistory)[self.boardString] >= 3:
            self.win = "draw"
        #TODO: Add win conditions

    #Functions for parsing
    def boardToString(self):
        """Serializes the board to FEN-like string."""
        #TODO: Parse your board to agreed Boardstring
        boardstring = ""
        self.boardString = boardstring
        return boardstring

    def parseMoveString(self, move_str):
        """
        Parses a move string into internal move representation.
        """
        #TODO: Parse the move_str to your desired move variant
        move = [[0,1],[0,1]]
        self.move = move

    #TODO: Add any help functions you may need to reduce double coding
