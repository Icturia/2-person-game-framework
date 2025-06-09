from gat import Game
import numpy as np

class Eval:
    def __init__(self, 
                 turn= None, 
                 board=None,
                 grid_size = None,
                 moves_generally_possible = None,
                 valid_moves = None):
        
        self.turn = turn if turn is not None else "r"
        
        # Use provided board or default to the standard board setup
        self.board = board if board is not None else np.array([
            ["r1", "r1", "0", "RG", "0", "r1", "r1"],
            ["0", "0", "r1", "0", "r1", "0", "0"],
            ["0", "0", "0", "r1", "0", "0", "0"],
            ["0", "0", "0", "0", "0", "0", "0"],
            ["0", "0", "0", "b1", "0", "0", "0"],
            ["0", "0", "b1", "0", "b1", "0", "0"],
            ["b1", "b1", "0", "BG", "0", "b1", "b1"]
        ])

        #Use provided or default grid size
        self.grid_size = grid_size if grid_size is not None else 7

        if moves_generally_possible is None:
            self.moves_generally_possible = []
        else:
            self.moves_generally_possible = list(moves_generally_possible)

        if valid_moves is None:
            self.valid_moves = []
        else:
            self.valid_moves = list(valid_moves)

    def clone_with_board(self, board):
        """Return a new Eval instance with same weights & turn, but replaced board."""
        return Eval(
            turn=self.turn,
            board=board.copy(),
            grid_size=self.grid_size,
            moves_generally_possible=list(self.moves_generally_possible),
            valid_moves=list(self.valid_moves),
        )

        
    def generate_all_moves(self):
        self.moves_generally_possible = [
            np.array([[x1,y1],[x2,y2]])
            for x1 in range(self.grid_size)
            for y1 in range(self.grid_size)
            for x2 in range(self.grid_size)
            for y2 in range(self.grid_size)
            if (x1,y1) != (x2,y2) # Excludes stay in place moves, change, if your game allows these
        ]
    
    def get_possible_moves(self):
        self.valid_moves = []
        for move in self.moves_generally_possible:
            # determine how many soldiers you're moving
            (r0, c0), (r1, c1) = move
            cap = abs(r1 - r0) + abs(c1 - c0)

            g = Game(turn=self.turn, oldBoard=self.board.copy(),
                    move=move,
                    moveCap=cap)

            g.validMove()
            if g.valid:
                self.valid_moves.append(move)


    def evaluateScore(self, xMidVertical, xMidHorizontal, xEndLine, xMaterialBalance, xCluster, xKing):
        return (
                    xMidVertical   * self.closeMidVertical()   +
                    xMidHorizontal * self.closeMidHorizontal() +
                    xEndLine       * self.closeEndLine()       +
                    xMaterialBalance * self.materialBalance()  +
                    xCluster       * self.clusterAnalysis()    +
                    xKing          * self.safetyOfVIP("RG" if self.turn=="r" else "BG")
                )

    def closeMidVertical(self):
        """
        Returns a score based on how many of the current player's pieces
        are located near the vertical center column. Pieces closer to the
        middle column contribute more to the score.
        """
        mid_col = self.grid_size // 2
        score = 0
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                piece = self.board[row][col]
                # Check if there is a piece of the current player at (row, col)
                if isinstance(piece, str) and piece.startswith(self.turn):
                    distance = abs(col - mid_col)
                    # The closer the piece is to mid_col, the higher its contribution
                    score += (self.grid_size - distance)
        return score


    def closeMidHorizontal(self):
        """
        Returns a score based on how many of the current player's pieces
        are located near the horizontal center row. Pieces closer to the
        middle row contribute more to the score.
        """
        mid_row = self.grid_size // 2
        score = 0
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                piece = self.board[row][col]
                # Check if there is a piece of the current player at (row, col)
                if isinstance(piece, str) and piece.startswith(self.turn):
                    distance = abs(row - mid_row)
                    # The closer the piece is to mid_row, the higher its contribution
                    score += (self.grid_size - distance)
        return score


    def closeEndLine(self):
        """
        Returns a score based on how close the current player's pieces
        are to the opponent’s baseline. Pieces closer to that baseline
        contribute more to the score.
        """
        # Determine the enemy baseline: 
        #   - If it’s Red’s turn, Red’s enemy baseline is the bottom row (grid_size - 1).
        #   - If it’s Blue (or Black)’s turn, their enemy baseline is the top row (0).
        if self.turn == "r":
            enemy_baseline = self.grid_size - 1
        else:
            enemy_baseline = 0

        score = 0
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                piece = self.board[row][col]
                # Check if there is a piece of the current player at (row, col)
                if isinstance(piece, str) and piece.startswith(self.turn):
                    distance = abs(row - enemy_baseline)
                    # The closer the piece is to the enemy baseline, the higher its contribution
                    score += (self.grid_size - distance)
        return score


    def materialBalance(self):
        """
        Returns a score representing the material balance:
        (sum of current player's piece counts) minus (sum of opponent's piece counts).
        Regular pieces like "r2" count as 2, "r3" as 3, and guards ("RG"/"BG") count as 1.
        """
        score = 0
        for row in range(self.grid_size):
            for col in range(self.grid_size):
                piece = self.board[row][col]
                if isinstance(piece, str) and len(piece) >= 2:
                    owner = piece[0]  # 'r' or 'b'
                    # Determine count: if second character is a digit, use that (and any following digits)
                    if piece[1].isdigit():
                        count = int(piece[1:])
                    else:
                        count = 1  # Guards ("RG"/"BG") or other non-numeric suffixes
                    if owner == self.turn:
                        score += count
                    else:
                        score -= count
        return score


    def clusterAnalysis(self):
        """
        Returns a score based on the player's clusters of pieces.
        A cluster is any group of two or more adjacent (orthogonally connected)
        pieces belonging to the current player. Larger clusters contribute more
        to the score (size^2 for each cluster).
        """
        visited = [[False] * self.grid_size for _ in range(self.grid_size)]
        score = 0

        def dfs(r, c):
            """Perform DFS to count the size of the cluster starting at (r, c)."""
            stack = [(r, c)]
            visited[r][c] = True
            count = 0

            while stack:
                x, y = stack.pop()
                count += 1
                for dx, dy in [(1,0),(-1,0),(0,1),(0,-1)]:
                    nx, ny = x + dx, y + dy
                    if (
                        0 <= nx < self.grid_size
                        and 0 <= ny < self.grid_size
                        and not visited[nx][ny]
                    ):
                        piece = self.board[nx][ny]
                        if isinstance(piece, str) and piece.startswith(self.turn):
                            visited[nx][ny] = True
                            stack.append((nx, ny))
            return count

        for row in range(self.grid_size):
            for col in range(self.grid_size):
                piece = self.board[row][col]
                if (
                    isinstance(piece, str)
                    and piece.startswith(self.turn)
                    and not visited[row][col]
                ):
                    cluster_size = dfs(row, col)
                    if cluster_size > 1:
                        score += cluster_size ** 2
        return score

    
    def safetyOfVIP(self, king):
        """
        Returns a score representing the safety of the VIP (king).
        The VIP's position is given by the string `king` (e.g., "RG" or "BG").
        Being close to friendly pieces increases safety, while being close
        to enemy pieces decreases safety. We measure proximity using Manhattan distance.
        """
        # Locate the VIP on the board
        vip_pos = None
        for r in range(self.grid_size):
            for c in range(self.grid_size):
                if self.board[r][c] == king:
                    vip_pos = (r, c)
                    break
            if vip_pos is not None:
                break

        if vip_pos is None:
            # If the VIP is not found, return a neutral score
            return 0

        vip_row, vip_col = vip_pos
        score = 0

        for r in range(self.grid_size):
            for c in range(self.grid_size):
                piece = self.board[r][c]
                if isinstance(piece, str) and len(piece) >= 2:
                    owner = piece[0]  # 'r' or 'b'
                    # Skip the VIP itself
                    if (r, c) == vip_pos:
                        continue

                    # Compute Manhattan distance from VIP to this piece
                    distance = abs(vip_row - r) + abs(vip_col - c)
                    # The closer the piece, the larger the contribution weight
                    weight = max(self.grid_size - distance, 0)

                    if owner == self.turn:
                        # Friendly piece: add to score
                        score += weight
                    else:
                        # Enemy piece: subtract from score
                        score -= weight

        return score

"""
#Create instance of class
eval = Eval()
print(eval.grid_size)
eval.generate_all_moves()
print(f"Generated {len(eval.moves_generally_possible)} moves.")
#print(eval.moves_generally_possible[:10])  # Print first 10 moves as an example
eval.get_possible_moves()
print(eval.valid_moves)
"""