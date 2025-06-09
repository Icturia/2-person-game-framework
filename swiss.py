import random
import os
import json
from collections import defaultdict

# Please provide a players.txt which contains every participants name with their points. 
# The participants and their points should be seperated by an space
# Each participant in one line
PAIRING_HISTORY_FILE = "pairings_history.json"

def load_players(file_path):
    players = []
    with open(file_path, 'r') as f:
        for line in f:
            name, points = line.strip().split()
            players.append((name, int(points)))
    return players

def load_pairing_history():
    if os.path.exists(PAIRING_HISTORY_FILE):
        with open(PAIRING_HISTORY_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_pairing_history(history):
    with open(PAIRING_HISTORY_FILE, 'w') as f:
        json.dump(history, f)

def swiss_pairing(players, history):
    # Group players by points
    score_groups = defaultdict(list)
    for name, points in players:
        score_groups[points].append(name)

    sorted_scores = sorted(score_groups.keys(), reverse=True)
    pairings = []
    used = set()
    carry_over = []

    for score in sorted_scores:
        group = score_groups[score] + carry_over
        carry_over = []
        i = 0
        while i < len(group):
            p1 = group[i]
            if p1 in used:
                i += 1
                continue
            paired = False
            for j in range(i+1, len(group)):
                p2 = group[j]
                if p2 in used or (p1 in history and p2 in history[p1]):
                    continue
                pairings.append((p1, p2))
                used.add(p1)
                used.add(p2)
                # Record the pairing
                history.setdefault(p1, []).append(p2)
                history.setdefault(p2, []).append(p1)
                paired = True
                break
            if not paired:
                carry_over.append(p1)
            i += 1

    # If any unpaired players remain, continue trying to pair them
    while len(carry_over) >= 2:
        p1 = carry_over.pop(0)
        p2 = carry_over.pop(0)
        pairings.append((p1, p2))
        history.setdefault(p1, []).append(p2)
        history.setdefault(p2, []).append(p1)

    # If still an odd player remains, assign a bye
    if len(carry_over) == 1:
        pairings.append((carry_over[0], "BYE"))

    return pairings, history

def main():
    players = load_players('players.txt')
    history = load_pairing_history()
    pairings, updated_history = swiss_pairing(players, history)
    print("Round Pairings:")
    for p1, p2 in pairings:
        print(f"{p1} vs {p2}")
    save_pairing_history(updated_history)

if __name__ == "__main__":
    main()
