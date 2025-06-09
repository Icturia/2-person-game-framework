import numpy as np
from collections import Counter
import re

class Game:
    """
    Implementation of "Jump Sturdy" adapted to the common Game template.
    Supports:
      - FEN-like board string serialization / parsing
      - Single- and double-step jumping rules with capture
      - Corner restrictions and out-of-bounds checks
      - Threefold repetition draw
      - Turn management and win determination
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
        # 1) Game identity & connections
        self.id = id
        self.p1Connected = p1Connected
        self.p2Connected = p2Connected
        self.ready = ready

        # 2) Turn & board
        self.turn = turn
        if oldBoard is not None:
            self.oldBoard = oldBoard.copy()
        else:
            self.oldBoard = self._init_default_board()

        # 3) Move storage
        self.move = move if isinstance(move, np.ndarray) else np.array([[None,None],[None,None]])
        self.valid = valid
        self.valueError = valueError
        self.win = win

        # 4) FEN-like string and history
        if boardString is not None:
            self.boardString = boardString
        else:
            self.boardString = self.boardToString()
        self.positionHistory = list(positionHistory) if positionHistory else []
        self.record_position()

    def _init_default_board(self):
        # 8×8 starting layout with corner blockers 'N'
        arr = np.array([
            ["N","r","r","r","r","r","r","N"],
            [0,   "r","r","r","r","r","r",   0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,0,0,0,0,0,0,0],
            [0,   "b","b","b","b","b","b",   0],
            ["N","b","b","b","b","b","b","N"]
        ], dtype=object)
        return arr

    def clone(self):
        return Game(
            turn=self.turn,
            oldBoard=self.oldBoard,
            boardString=None,
            move=None,
            valid=self.valid,
            valueError=self.valueError,
            win=self.win,
            p1Connected=self.p1Connected,
            p2Connected=self.p2Connected,
            id=self.id,
            ready=self.ready,
            positionHistory=self.positionHistory
        )

    def record_position(self):
        self.positionHistory.append(self.boardString)

    def connectP1(self): self.p1Connected = True
    def connectP2(self): self.p2Connected = True
    def bothConnected(self): return self.p1Connected and self.p2Connected

    def playTurn(self, player, move_str):
        # Reject out-of-turn
        if (player==0 and self.turn!="r") or (player==1 and self.turn!="b"):
            self.win = "b" if self.turn=="r" else "r"
            return
        # Parse, validate, execute
        try:
            self.parseMoveString(move_str)
        except:
            self.win = "b" if self.turn=="r" else "r"
            return
        if self.validMove():
            self.doMove()
            self.boardToString()
            self.record_position()
        else:
            self.win = "b" if self.turn=="r" else "r"

    def validMove(self):
        # corner exclusion
        corners = {(0,0),(0,7),(7,0),(7,7)}
        (r0,c0),(r1,c1) = self.move
        if (r0,c0) in corners or (r1,c1) in corners:
            self.valid=False; return False
        # bounds
        for r,c in [self.move[0], self.move[1]]:
            if r<0 or r>7 or c<0 or c>7:
                self.valid=False; return False
        src = self.oldBoard[r0,c0]
        dst = self.oldBoard[r1,c1]
        # empty source
        if src==0 or src=="N": self.valid=False; return False
        # ownership
        if (self.turn=="r" and not str(src).startswith("r")) or \
           (self.turn=="b" and not str(src).startswith("b")):
            self.valid=False; return False
        # determine single vs double
        single = len(src)==1
        double = not single
        dr,dc = abs(r1-r0), abs(c1-c0)
        # movement rule
        if single:
            if dr>1 or dc>1 or (dr and dc): self.valid=False; return False
        else:
            if not (dr in (1,2) and dc in (1,2) and (dr!=0 or dc!=0)):
                self.valid=False; return False
        # capture logic: cannot capture taller stacks
        if dst not in (0,"N"):  # there is a piece
            h_dst = len(str(dst))
            if single:
                can_capture = dr==1 and dc==1
            else:
                can_capture = True
            if not can_capture or (len(str(src))< h_dst):
                self.valid=False; return False
        self.valid=True
        return True

    def doMove(self):
        (r0,c0),(r1,c1) = self.move
        src = self.oldBoard[r0,c0]
        dst = self.oldBoard[r1,c1]
        # remove from source
        if isinstance(src,int): cnt0=0
        else: cnt0 = len(str(src))
        # determine moved count
        if cnt0>1:
            # split tower: always move full double-steps? original moves full stack
            move_count = 2 if self.turn==self.turn else 1
        else:
            move_count = 1
        # but Jump Sturdy always moves entire stack over 1 or 2 steps
        moved = src
        self.oldBoard[r0,c0] = 0
        # stacking on destination
        if dst==0:
            self.oldBoard[r1,c1] = moved
        else:
            # combine or overwrite
            new = str(dst)+str(moved)
            self.oldBoard[r1,c1] = new
        # switch turn
        self.changeTurns()

    def changeTurns(self):
        self.turn = "b" if self.turn=="r" else "r"

    def determinateWinner(self):
        # threefold
        if Counter(self.positionHistory)[self.boardString]>=3:
            self.win="draw"; return
        # baseline win: reach opponent baseline
        top = self.oldBoard[0]
        bot = self.oldBoard[7]
        if any(str(x).startswith("r") for x in top): self.win="r"; return
        if any(str(x).startswith("b") for x in bot): self.win="b"; return
        self.win=None

    def boardToString(self):
        rows=[]
        for r in range(7,-1,-1):
            empty=0; row_str=""
            for c in range(8):
                cell = self.oldBoard[r,c]
                if cell==0 or cell=="N": empty+=1
                else:
                    if empty>0: row_str+=str(empty); empty=0
                    row_str+=str(cell)
            if empty>0: row_str+=str(empty)
            rows.append(row_str)
        self.boardString = "/".join(rows)+" "+self.turn
        return self.boardString

    def parseMoveString(self, mv:str):
        try:
            a,b = mv.split('-')
            def tocoord(p):
                col = ord(p[0].upper())-ord('A')
                row = 8-int(p[1])
                return [row,col]
            self.move = np.array([tocoord(a), tocoord(b)])
        except:
            raise ValueError("Invalid move format")