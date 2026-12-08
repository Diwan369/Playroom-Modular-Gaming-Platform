from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import PasswordChangeView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy

from game.models import Game

from .forms import ProfileForm, RegistrationForm


def register(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    form = RegistrationForm(request.POST or None)
    if form.is_valid():
        user = form.save()
        login(request, user)
        return redirect('accounts:dashboard')
    return render(request, 'accounts/register.html', {'form': form})


@login_required
def dashboard(request):
    games = Game.objects.filter(owner=request.user)
    return render(request, 'accounts/dashboard.html', {
        'games': games[:5],
        'total_games': games.count(),
        'wins': games.filter(status='won', winner=1, player1_is_ai=False).count(),
        'draws': games.filter(status='draw').count(),
    })


@login_required
def profile(request):
    form = ProfileForm(request.POST or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


class AccountPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/password_change.html'
    success_url = reverse_lazy('accounts:profile')
