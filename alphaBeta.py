import time
import json
import numpy as np
from gat import Game
from evaluation import Eval
import random

class TimeoutException(Exception):
    """Raised when the time budget for search is exceeded."""
    pass

class AlphaBetaEngine:
    def __init__(self, config_path: str, time_ms: int = 1000):
        """
        config_path: path to JSON file with evaluation weights (or None to set later)
        time_ms:     per-move time budget in milliseconds
        """
        if config_path:
            with open(config_path, 'r') as f:
                self.config = json.load(f)
        else:
            self.config = {}
        self.time_ms = time_ms

    def search(self, board: np.ndarray, turn: str) -> np.ndarray:
        """
        Iterative-deepening alpha-beta search on `board` with side-to-move `turn`.
        Returns best move as a 2×2 numpy array [[r0,c0],[r1,c1]].
        """
        # Initialize root game
        self.root_game = Game(
            oldBoard        = board.copy(),
            positionHistory = [],
            turn            = turn
        )
        self.deadline  = time.time() + self.time_ms/1000.0
        self.turn      = turn
        self.grid_size = board.shape[0]

        # grab a quick list of legal moves
        ev0 = Eval(turn=turn, board=board.copy(), grid_size=board.shape[0])
        ev0.generate_all_moves()
        ev0.get_possible_moves()
        if not ev0.valid_moves:
            # truly no moves => (stalemate?) just return None
            return None
        # pick the random move as a safe fallback
        best_move = random.choice(ev0.valid_moves)

        depth     = 1
        try:
            while True:
                val, mv = self._alphabeta_root(depth)
                best_move = mv
                depth    += 1
        except TimeoutException:
            pass

        return best_move

    def _check_time(self):
        if time.time() > self.deadline:
            raise TimeoutException()

    def _turn_index(self):
        return 0 if self.turn == "r" else 1

    def _alphabeta_root(self, depth: int):
        alpha, beta         = -np.inf, np.inf
        best_value, best_mv = -np.inf, None

        # generate moves for root side
        ev_root = Eval(turn=self.root_game.turn,
                       board=self.root_game.oldBoard,
                       grid_size=self.grid_size)
        ev_root.generate_all_moves()
        ev_root.get_possible_moves()
        moves = ev_root.valid_moves

        # --- MOVE ORDERING START ---
        scored = []
        for mv in moves:
            gq = self.root_game.clone()
            gq.move = mv
            gq.doMove()
            evq = Eval(turn=gq.turn, board=gq.oldBoard, grid_size=self.grid_size)
            score = evq.evaluateScore(
                self.config["xMidVertical"],
                self.config["xMidHorizontal"],
                self.config["xEndLine"],
                self.config["xMaterialBalance"],
                self.config["xCluster"],
                self.config["xKing"]
            )
            scored.append((score, mv))
        reverse = (self.root_game.turn == "r")
        scored.sort(key=lambda x: x[0], reverse=reverse)
        moves = [mv for (_s, mv) in scored]
        # --- MOVE ORDERING END ---

        for mv in moves:
            self._check_time()

            g = self.root_game.clone()
            g.move = mv
            g.doMove()
            g.determinateWinner()

            if g.win is not None:
                if g.win == "draw":
                    score = 0
                elif g.win == self.turn:
                    score = +10000
                else:
                    score = -10000
            else:
                score = self._alphabeta(
                    game       = g,
                    depth      = depth - 1,
                    alpha      = alpha,
                    beta       = beta,
                    player_idx = 1 - self._turn_index()
                )

            if score > best_value:
                best_value, best_mv = score, mv
            alpha = max(alpha, best_value)

        return best_value, best_mv

    def _alphabeta(self, game: Game, depth: int,
                   alpha: float, beta: float,
                   player_idx: int) -> float:
        self._check_time()
        game.determinateWinner()

        # Terminal or depth-zero?
        if depth == 0 or game.win is not None:
            if game.win is not None:
                if game.win == "draw":
                    return 0
                elif game.win == self.turn:
                    return +10000
                else:
                    return -10000
            # Non-terminal leaf: heuristic evaluation
            ev_leaf = Eval(turn=game.turn,
                           board=game.oldBoard,
                           grid_size=self.grid_size)
            return ev_leaf.evaluateScore(
                self.config["xMidVertical"],
                self.config["xMidHorizontal"],
                self.config["xEndLine"],
                self.config["xMaterialBalance"],
                self.config["xCluster"],
                self.config["xKing"]
            )

        # generate moves for this node
        ev_node = Eval(turn=game.turn,
                       board=game.oldBoard,
                       grid_size=self.grid_size)
        ev_node.generate_all_moves()
        ev_node.get_possible_moves()
        moves = ev_node.valid_moves

        if not moves:
            # no legal moves => loss
            return -10000

        # --- MOVE ORDERING START (same pattern) ---
        scored = []
        for mv in moves:
            gq = game.clone()
            gq.move = mv
            gq.doMove()
            evq = Eval(turn=gq.turn, board=gq.oldBoard, grid_size=self.grid_size)
            s = evq.evaluateScore(
                self.config["xMidVertical"],
                self.config["xMidHorizontal"],
                self.config["xEndLine"],
                self.config["xMaterialBalance"],
                self.config["xCluster"],
                self.config["xKing"]
            )
            scored.append((s, mv))
        if player_idx == 0:
            scored.sort(key=lambda x: x[0], reverse=True)
        else:
            scored.sort(key=lambda x: x[0])
        moves = [mv for (_s, mv) in scored]
        # --- MOVE ORDERING END ---

        if player_idx == 0:  # maximizer
            value = -np.inf
            for mv in moves:
                self._check_time()
                g2 = game.clone()
                g2.move = mv
                g2.doMove()
                g2.determinateWinner()

                if g2.win is not None:
                    if g2.win == "draw":
                        return 0
                    elif g2.win == self.turn:
                        return +10000
                    else:
                        return -10000

                score = self._alphabeta(
                    game       = g2,
                    depth      = depth - 1,
                    alpha      = alpha,
                    beta       = beta,
                    player_idx = 1
                )
                value = max(value, score)
                alpha = max(alpha, value)
                if alpha >= beta:
                    break
            return value

        else:  # minimizer
            value = np.inf
            for mv in moves:
                self._check_time()
                g2 = game.clone()
                g2.move = mv
                g2.doMove()
                g2.determinateWinner()

                if g2.win is not None:
                    if g2.win == "draw":
                        return 0
                    elif g2.win == self.turn:
                        return +10000
                    else:
                        return -10000

                score = self._alphabeta(
                    game       = g2,
                    depth      = depth - 1,
                    alpha      = alpha,
                    beta       = beta,
                    player_idx = 0
                )
                value = min(value, score)
                beta  = min(beta, value)
                if beta <= alpha:
                    break
            return value
