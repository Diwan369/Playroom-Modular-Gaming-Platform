"""Pure Tic-Tac-Toe rules and AI. Board cells are 0 (empty), 1, or 2."""
import random

LINES = (
    (0, 1, 2), (3, 4, 5), (6, 7, 8),
    (0, 3, 6), (1, 4, 7), (2, 5, 8),
    (0, 4, 8), (2, 4, 6),
)


def get_winner(board):
    for first, second, third in LINES:
        if board[first] and board[first] == board[second] == board[third]:
            return board[first], (first, second, third)
    return 0, None


def best_move(board, player, level='hard'):
    """Choose a move; easy is random, medium sometimes random, hard uses minimax."""
    available = [index for index, cell in enumerate(board) if cell == 0]
    if not available:
        return None
    if level == 'easy' or (level == 'medium' and random.random() < 0.4):
        return random.choice(available)
    if len(available) == 9:
        return random.choice((0, 2, 4, 6, 8))

    opponent = 3 - player
    current = list(board)

    def minimax(turn):
        winner, _ = get_winner(current)
        if winner:
            return 1 if winner == player else -1
        if 0 not in current:
            return 0
        scores = []
        for index, cell in enumerate(current):
            if cell == 0:
                current[index] = turn
                scores.append(minimax(3 - turn))
                current[index] = 0
        return max(scores) if turn == player else min(scores)

    random.shuffle(available)
    best, best_score = available[0], -2
    for index in available:
        current[index] = player
        score = minimax(opponent)
        current[index] = 0
        if score > best_score:
            best, best_score = index, score
    return best
