from django.contrib import admin
from .models import Game

@admin.register(Game)
class GameAdmin(admin.ModelAdmin):
    list_display = ('id', 'player1_name', 'player2_name', 'mode', 'status', 'winner', 'created_at')
    list_filter = ('mode', 'status')
