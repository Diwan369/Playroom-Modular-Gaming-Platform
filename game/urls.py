from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('games/', views.library, name='games'),
    path('games/tictactoe/', views.index, name='tictactoe'),
    path('games/tictactoe/new/', views.index, name='index'),
    path('history/', views.history, name='history'),
    path('game/<int:pk>/', views.play, name='play'),
    path('game/<int:pk>/state/', views.state, name='state'),
    path('game/<int:pk>/move/', views.move, name='move'),
    path('game/<int:pk>/ai/', views.ai_move, name='ai_move'),
    path('game/<int:pk>/rematch/', views.rematch, name='rematch'),
]
