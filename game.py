"""Streak game rules + opponents, with Easy / Medium / Hard difficulty.

determine_winner is carried over from RPS-001. The difficulty decides how smart
the rival is: easy = random, hard = always adaptive, medium = half the time
adaptive. See experiment.py for the random-vs-adaptive measurement.
"""

import random

MOVES = ["rock", "paper", "scissors"]
BEATS = {"rock": "scissors", "paper": "rock", "scissors": "paper"}
DIFFICULTIES = ["easy", "medium", "hard"]


def determine_winner(player, computer):
    """Return 'win', 'lose', or 'tie' from the player's perspective (RPS-001)."""
    if player == computer:
        return "tie"
    if BEATS[player] == computer:
        return "win"
    return "lose"


def random_move(history=None):
    """Fair opponent: uniform random, ignores history."""
    return random.choice(MOVES)


def adaptive_move(history):
    """Rival: predict the player's likely next move from recent history and beat it."""
    if not history:
        return random.choice(MOVES)
    recent = history[-10:]
    counts = {m: recent.count(m) for m in MOVES}
    predicted = max(MOVES, key=lambda m: counts[m])
    for comp_move, beaten in BEATS.items():
        if beaten == predicted:
            return comp_move
    return random.choice(MOVES)


def computer_move(difficulty, history):
    """Pick the computer's move based on difficulty."""
    if difficulty == "easy":
        return random_move(history)
    if difficulty == "hard":
        return adaptive_move(history)
    # medium: half adaptive, half random
    return adaptive_move(history) if random.random() < 0.5 else random_move(history)
