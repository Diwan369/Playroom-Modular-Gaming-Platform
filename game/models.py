import random
from django.db import models
from django.conf import settings
from .games.tictactoe import logic


def default_board():
    return [0] * 9


class Game(models.Model):
    MODES = [('hvh', 'Human vs Human'), ('hva', 'Human vs AI'),
             ('avh', 'AI vs Human'), ('ava', 'AI vs AI')]
    LEVELS = [('easy', 'Easy'), ('medium', 'Medium'), ('hard', 'Hard (unbeatable)')]

    mode = models.CharField(max_length=3, choices=MODES, default='hvh')
    ai_level = models.CharField(max_length=6, choices=LEVELS, default='hard')
    player1_name = models.CharField(max_length=40)
    player1_symbol = models.CharField(max_length=2)
    player1_is_ai = models.BooleanField(default=False)
    player2_name = models.CharField(max_length=40)
    player2_symbol = models.CharField(max_length=2)
    player2_is_ai = models.BooleanField(default=False)
    board = models.JSONField(default=default_board)
    turn = models.PositiveSmallIntegerField(default=1)       # whose turn: 1 or 2
    status = models.CharField(max_length=7, default='playing')  # playing / won / draw
    winner = models.PositiveSmallIntegerField(default=0)     # 0 none, 1, 2
    created_at = models.DateTimeField(auto_now_add=True)
    owner = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='games',
        blank=True,
        null=True,
    )

    class Meta:
        ordering = ['-created_at']

    def save(self, *args, **kwargs):
        if self._state.adding:
            self.turn = random.choice([1, 2])  # random starter, like the CLI version
        super().save(*args, **kwargs)

    def players(self):
        return [
            {'name': self.player1_name, 'symbol': self.player1_symbol, 'is_ai': self.player1_is_ai},
            {'name': self.player2_name, 'symbol': self.player2_symbol, 'is_ai': self.player2_is_ai},
        ]

    def play(self, cell):
        if self.status != 'playing':
            raise ValueError('This game is already over.')
        if not isinstance(cell, int) or not 0 <= cell < 9 or self.board[cell] != 0:
            raise ValueError('Choose an empty square.')
        self.board[cell] = self.turn
        w, _ = logic.get_winner(self.board)
        if w:
            self.status, self.winner = 'won', w
        elif 0 not in self.board:
            self.status = 'draw'
        else:
            self.turn = 3 - self.turn
        self.save()

    def state(self, error=None):
        _, line = logic.get_winner(self.board)
        return {'board': self.board, 'turn': self.turn, 'status': self.status,
                'winner': self.winner, 'line': line, 'players': self.players(), 'error': error}

    def result(self):
        if self.status == 'won':
            return f'{self.players()[self.winner - 1]["name"]} won'
        return 'Draw' if self.status == 'draw' else 'In progress'

    def __str__(self):
        return f'{self.player1_name} vs {self.player2_name} ({self.get_mode_display()})'
