import os
import re
from collections import defaultdict

def analyze_game_log(file_path):
    """
    Parse one game log file and return:
      - winner_color: 'red' or 'blue'
      - win_reason: 'timeout', 'invalid', or 'normal'
      - move_count: total number of moves in the game
      - piece_counts: dict mapping #pieces moved -> count in this game
    """
    move_line_re = re.compile(r'^(Red|Blue) move: .*-(\d+)\b')
    finish_re    = re.compile(r'^Game finished.*win:\s*([rb])', re.IGNORECASE)

    move_count = 0
    piece_counts = defaultdict(int)
    winner_color = None
    win_reason = 'normal'

    with open(file_path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()

            # count moves and piece‐counts
            m = move_line_re.match(line)
            if m:
                move_count += 1
                pieces = int(m.group(2))
                piece_counts[pieces] += 1

            # detect game finish
            if line.startswith('Game finished'):
                # who won?
                fm = finish_re.search(line)
                if fm:
                    winner_color = 'red' if fm.group(1).lower() == 'r' else 'blue'

                # why?
                if 'Timeout' in line:
                    win_reason = 'timeout'
                elif 'Invalid Move' in line:
                    win_reason = 'invalid'
                else:
                    win_reason = 'normal'

    return winner_color, win_reason, move_count, piece_counts


def summarize_folder(folder_path):
    # overall counters
    games = 0
    total_moves = 0

    # wins[ color ][ reason ] -> count
    wins = {
        'red':   {'normal':0, 'timeout':0, 'invalid':0},
        'blue':  {'normal':0, 'timeout':0, 'invalid':0},
    }

    # global piece‐move distribution
    global_piece_counts = defaultdict(int)

    # walk txt files
    for fname in os.listdir(folder_path):
        if not fname.lower().endswith('.txt'):
            continue
        fullpath = os.path.join(folder_path, fname)
        games += 1

        winner, reason, moves, piece_counts = analyze_game_log(fullpath)
        total_moves += moves

        if winner in wins and reason in wins[winner]:
            wins[winner][reason] += 1

        # accumulate piece‐counts
        for pieces, cnt in piece_counts.items():
            global_piece_counts[pieces] += cnt

    # compute averages
    avg_moves_per_game = total_moves / games if games > 0 else 0

    # print summary
    print(f"Analyzed {games} game(s)\n")
    print("Wins by color and reason:")
    for color in ('red','blue'):
        print(f"  {color.title()}:")
        for reason in ('normal','timeout','invalid'):
            print(f"    {reason.title():7s}: {wins[color][reason]}")
    print()
    print(f"Average moves per game: {avg_moves_per_game:.2f}\n")

    print("Distribution of moves by pieces moved:")
    for pieces in sorted(global_piece_counts):
        print(f"  {pieces:2d} piece(s): {global_piece_counts[pieces]}")

if __name__ == "__main__":
    import argparse
    p = argparse.ArgumentParser(
        description="Summarize game‐log .txt files in a folder"
    )
    p.add_argument(
        "folder",
        help="Path to the folder containing your game log .txt files"
    )
    args = p.parse_args()

    summarize_folder(args.folder)
