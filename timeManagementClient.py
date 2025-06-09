import json
import numpy as np
from scipy.stats import beta

class TimeAllocator:
    def __init__(self, config_path: str):
        with open(config_path, 'r') as f:
            cfg = json.load(f)
        self.M = cfg.get("expected_moves", 60)

    def allocate(self, remaining_time_ms: float, moves_done: int) -> float:
        M, d = self.M, moves_done
        buffer = remaining_time_ms / 20.0
        usable = max(0.0, remaining_time_ms - buffer)

        # If we’ve exhausted expected moves, just split evenly
        remaining_moves = max(1, M - d)
        if d+1 > M:
            return usable / remaining_moves

        # Beta(2,2) density at i/M
        x = (d + 1) / M
        w_next = beta.pdf(x, 2, 2)  # ~6 x (1-x)

        # Sum of densities from i=d+1..M
        ks = np.arange(d+1, M+1)
        ws = beta.pdf(ks / M, 2, 2)
        total_w = ws.sum()

        if total_w <= 0:
            return usable / remaining_moves

        return usable * (w_next / total_w)