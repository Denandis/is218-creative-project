"""The AI/design experiment: does the adaptive opponent beat a random one?

We play ONE fixed list of player moves against both opponents and measure a
single number — the computer's win rate — so the opponent is the only thing
that changes. Run:  python experiment.py
"""

import random
import game


def computer_win_rate(opponent, player_moves):
    """Play the given list of player moves against `opponent`; return the share
    of rounds the COMPUTER wins."""
    wins, history = 0, []
    for move in player_moves:
        comp = opponent(history)
        if game.determine_winner(move, comp) == "lose":  # player loses => computer wins
            wins += 1
        history.append(move)
    return wins / len(player_moves)


def patterned_player(n):
    """A human-ish player who favors rock and is a bit predictable."""
    return random.choices(game.MOVES, weights=[0.5, 0.3, 0.2], k=n)


def random_player(n):
    return [random.choice(game.MOVES) for _ in range(n)]


if __name__ == "__main__":
    random.seed(42)
    n = 300
    patterned = patterned_player(n)
    truly_random = random_player(n)

    print(f"Computer win rate over {n} rounds (same move list per block):\n")
    print("  On a PATTERNED (predictable) player:")
    print(f"    random opponent  : {computer_win_rate(game.random_move, patterned):5.1%}")
    print(f"    adaptive opponent: {computer_win_rate(game.adaptive_move, patterned):5.1%}")
    print("\n  On a TRULY RANDOM player:")
    print(f"    random opponent  : {computer_win_rate(game.random_move, truly_random):5.1%}")
    print(f"    adaptive opponent: {computer_win_rate(game.adaptive_move, truly_random):5.1%}")
    print("\nExpected: adaptive clearly beats random on patterned play; about equal (~1/3) on random play.")
