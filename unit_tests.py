import unittest
import re
import numpy as np
from evaluation import Eval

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

class TestMoveGeneration(unittest.TestCase):
    cases = [
        # 1
        ("7/2r4RG3/3r13/7/7/2b11b32/1b21BG3 b", 19, [
            "B1-B2-1","B1-B3-2","B1-C1-1","B1-A1-1",
            "D1-D2-1","D1-E1-1","D1-C1-1",
            "C2-C3-1","C2-C1-1","C2-D2-1","C2-B2-1",
            "E2-E3-1","E2-E4-2","E2-E5-3","E2-E1-1",
            "E2-F2-1","E2-G2-2","E2-D2-1","E2-C2-2"
        ]),
        # 2
        ("1r1b3RGr12/3r13/3r13/7/3r21b21/3b13/3BG3 b", 16, [
            "D1-C1-1","D1-E1-1","D2-C2-1","D2-E2-1",
            "F3-E3-1","F3-D3-2","F3-F2-1","F3-F1-2","F3-G3-1",
            "F3-F4-1","F3-F5-2",
            "C7-B7-1","C7-D7-1","C7-C6-1","C7-C5-2","C7-C4-3"
        ]),
        # 3
        ("r1r11RG1r1r1/2r11r12/3r13/7/3b13/2b11b12/b1b11BG1b1b1 r", 25, [
            "A7-A6-1","A7-B7-1","B7-A7-1","B7-B6-1","B7-C7-1",
            "C6-B6-1","C6-C5-1","C6-C7-1","C6-D6-1",
            "D7-C7-1","D7-D6-1","D7-E7-1",
            "D5-C5-1","D5-D4-1","D5-D6-1","D5-E5-1",
            "E6-D6-1","E6-E5-1","E6-E7-1","E6-F6-1",
            "F7-E7-1","F7-F6-1","F7-G7-1","G7-F7-1","G7-G6-1"
        ]),
        # 4
        ("7/2r14/3b11RG1/3r13/7/2b11b12/3BG3 b", 15, [
            "D5-D6-1","D5-D4-1","D5-C5-1","D5-E5-1",
            "C2-C3-1","C2-C1-1","C2-B2-1","C2-D2-1",
            "E2-E3-1","E2-E1-1","E2-D2-1","E2-F2-1",
            "D1-D2-1","D1-C1-1","D1-E1-1"
        ]),
        # 5
        ("7/7/3r1BG2/4r1RG1/7/7/7 r", 10, [
            "D5-D6-1","D5-D4-1","D5-C5-1","D5-E5-1",
            "E4-E5-1","E4-E3-1","E4-D4-1",
            "F4-F5-1","F4-F3-1","F4-G4-1"
        ]),
        # 6
        ("3RG3/r11r11r11r1/1r11r11r11/7/1b11b11b11/b11b11b11b1/3BG3 r", 29, [
            *[f"{m}-1" for m in [
                "A6-A7","A6-B6","A6-A5","B5-B6","B5-A5",
                "B5-B4","B5-C5","C6-C7","C6-B6","C6-C5",
                "C6-D6","D7-C7","D7-D6","D7-E7","D5-D6",
                "D5-C5","D5-D4","D5-E5","E6-E7","E6-D6",
                "E6-E5","E6-F6","F5-F6","F5-E5","F5-F4",
                "F5-G5","G6-G7","G6-F6","G6-G5"
            ]]
        ]),
        # 7
        ("r1r11RG1r1r1/3r33/3b23/7/7/4b12/b1b11BG1b1b1 r", 18, [
            "A7-A6-1","A7-B7-1","B7-B6-1","B7-A7-1","B7-C7-1",
            "D7-C7-1","D7-E7-1","F7-E7-1","F7-F6-1","F7-G7-1",
            "D6-A6-3","D6-B6-2","D6-C6-1","D6-E6-1","D6-F6-2","D6-G6-3", "G7-G6-1", "G7-F7-1"
        ]),
        # 8
        ("7/BG6/7/RG6/6r1/7/7 r", 6, [
            "G3-F3-1","G3-G2-1","G3-G4-1",
            "A4-B4-1","A4-A3-1","A4-A5-1"
        ]),
        #9
        ("3RG3/1r25/7/3r3b42/1b1BG4/4b12/7 r", 17, [
            "D7-C7-1","D7-E7-1","D7-D6-1",
            "B6-B7-1","B6-B5-1","B6-A6-1","B6-C6-1",
            "B6-B4-2","B6-D6-2",
            "D4-D5-1","D4-D3-1","D4-C4-1",
            "D4-D6-2","D4-D2-2","D4-B4-2",
            "D4-D1-3","D4-A4-3"
        ]),
        #10
        ("7/1b44b3/7/2BG4/3r13/2r1RG3/7 r", 8, [
            "D3-D4-1","D3-C3-1","D3-E3-1",
            "C2-C3-1","C2-B2-1","C2-C1-1",
            "D2-E2-1","D2-D1-1"
        ]),
        #11
        ("7/7/BG6/RG6/6r1/7/7 r", 6, [
            "A4-B4-1","A4-A3-1","A4-A5-1",
            "G3-F3-1","G3-G2-1","G3-G4-1"
        ]),
        #12
        ("3RG3/7/7/r16/r16/7/b42BG3 b", 7, [
            "D1-C1-1","D1-E1-1","D1-D2-1",
            "A1-B1-1","A1-A2-1","A1-C1-2","A1-A3-2"
        ])
    ]

    def test_situations(self):
        for idx, (board_str, exp_count, exp_moves) in enumerate(self.cases, start=1):
            with self.subTest(i=idx):
                board, turn = stringToBoard(board_str, 7)
                ev = Eval(turn=turn, board=board, grid_size=7)
                ev.generate_all_moves()
                ev.get_possible_moves()

                got = sorted(moveToString(m, 7) for m in ev.valid_moves)
                want = sorted(exp_moves)

                self.assertEqual(len(got), exp_count,
                    f"Case#{idx}: expected {exp_count} moves, got {len(got)}")
                self.assertListEqual(
                    got, want,
                    f"Case#{idx}: moves differ\n GOT: {got}\nWANT: {want}"
                )

if __name__ == "__main__":
    unittest.main()
