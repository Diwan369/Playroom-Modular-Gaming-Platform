import json
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST
from .games.tictactoe import logic
from .models import Game

SYMBOLS = ['X', 'O', '★', '♥', '◆', '☻']


def _create(request, mode, level, n1, s1, n2, s2):
    ai2 = mode == 'hva'
    return Game.objects.create(
        owner=request.user,
        mode=mode, ai_level=level,
        player1_name=(n1 or '').strip()[:40] or 'Player 1', player1_symbol=s1, player1_is_ai=False,
        player2_name=(n2 or '').strip()[:40] or ('Computer' if ai2 else 'Player 2'),
        player2_symbol=s2, player2_is_ai=ai2)


def home(request):
    return render(request, 'game/home.html')


def library(request):
    return render(request, 'game/library.html')


@login_required
def index(request):
    error = None
    if request.method == 'POST':
        p = request.POST
        mode = p.get('mode') if p.get('mode') in ('hvh', 'hva') else 'hvh'
        level = p.get('ai_level') if p.get('ai_level') in dict(Game.LEVELS) else 'hard'
        s1, s2 = (p.get('p1_symbol') or '').strip()[:2], (p.get('p2_symbol') or '').strip()[:2]
        if not s1 or not s2 or s1.lower() == s2.lower():
            error = 'Pick two different symbols.'
        else:
            g = _create(request, mode, level, p.get('p1_name'), s1, p.get('p2_name'), s2)
            return redirect('play', g.pk)
    modes = (('hvh', 'Player vs Player'), ('hva', 'Player vs AI'))
    return render(request, 'game/index.html', {'symbols': SYMBOLS, 'modes': modes,
                                               'levels': Game.LEVELS, 'error': error})


def _get_game(request, pk):
    return get_object_or_404(Game, pk=pk, owner=request.user)


@login_required
def play(request, pk):
    return render(request, 'game/play.html', {'game': _get_game(request, pk), 'cells': range(9)})


@login_required
def state(request, pk):
    return JsonResponse(_get_game(request, pk).state())


@login_required
@require_POST
def move(request, pk):
    g = _get_game(request, pk)
    try:
        data = json.loads(request.body or '{}')
        candidate = data.get('cell') if isinstance(data, dict) else None
        cell = candidate if isinstance(candidate, int) and not isinstance(candidate, bool) else None
    except (TypeError, ValueError, json.JSONDecodeError):
        cell = None
    if cell is None:
        return JsonResponse(g.state('Choose a valid square.'), status=400)
    if g.status != 'playing':
        return JsonResponse(g.state('Game is over.'), status=400)
    if g.players()[g.turn - 1]['is_ai']:
        return JsonResponse(g.state("It is the computer's turn."), status=400)
    if not 0 <= cell <= 8 or g.board[cell] != 0:
        return JsonResponse(g.state('That square is taken.'), status=400)
    g.play(cell)
    return JsonResponse(g.state())


@login_required
@require_POST
def ai_move(request, pk):
    g = _get_game(request, pk)
    if g.status == 'playing' and g.players()[g.turn - 1]['is_ai']:
        g.play(logic.best_move(g.board, g.turn, g.ai_level))
    return JsonResponse(g.state())


@login_required
@require_POST
def rematch(request, pk):
    o = _get_game(request, pk)
    g = Game.objects.create(
        owner=o.owner,
        mode=o.mode, ai_level=o.ai_level,
        player1_name=o.player1_name, player1_symbol=o.player1_symbol, player1_is_ai=o.player1_is_ai,
        player2_name=o.player2_name, player2_symbol=o.player2_symbol, player2_is_ai=o.player2_is_ai)
    return redirect('play', g.pk)


@login_required
def history(request):
    owned_games = Game.objects.filter(owner=request.user)
    games = owned_games[:50]
    return render(request, 'game/history.html', {
        'games': games,
        'total': owned_games.count(),
        'draws': owned_games.filter(status='draw').count(),
    })
