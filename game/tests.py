import json
import re

from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .games.tictactoe import logic
from .models import Game


class TicTacToeLogicTests(TestCase):
    def test_detects_winner_and_winning_line(self):
        winner, line = logic.get_winner([1, 1, 1, 2, 0, 0, 2, 0, 0])

        self.assertEqual(winner, 1)
        self.assertEqual(line, (0, 1, 2))

    def test_hard_ai_takes_a_winning_move(self):
        move = logic.best_move([1, 1, 0, 2, 2, 0, 0, 0, 0], 1)

        self.assertEqual(move, 2)

    def test_ai_returns_no_move_for_a_full_board(self):
        self.assertIsNone(logic.best_move([1, 2, 1, 1, 2, 2, 2, 1, 1], 1))


class PlatformTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='player', password='A-strong-pass-284!')

    def test_home_library_setup_and_auth_pages_render(self):
        names = ('home', 'games', 'accounts:login', 'accounts:register')

        for name in names:
            with self.subTest(page=name):
                self.assertEqual(self.client.get(reverse(name)).status_code, 200)

    def test_registration_creates_and_logs_in_user(self):
        response = self.client.post(reverse('accounts:register'), {
            'username': 'new-player',
            'email': 'new@example.com',
            'password1': 'A-strong-pass-284!',
            'password2': 'A-strong-pass-284!',
        })

        self.assertRedirects(response, reverse('accounts:dashboard'))
        self.assertTrue(User.objects.filter(username='new-player').exists())

    def test_signed_in_navigation_shows_profile_identity(self):
        self.client.force_login(self.user)

        response = self.client.get(reverse('home'))

        self.assertContains(response, 'player · Profile')
        self.assertContains(response, reverse('accounts:profile'))

    def test_logged_in_game_is_saved_to_the_owner(self):
        self.client.force_login(self.user)
        response = self.client.post(reverse('index'), {
            'mode': 'hvh',
            'p1_symbol': 'X',
            'p2_symbol': 'O',
        })

        game = Game.objects.get()
        self.assertEqual(game.owner, self.user)
        self.assertRedirects(response, reverse('play', args=[game.pk]))

    def test_game_setup_requires_login_for_get_and_post(self):
        setup_url = reverse('index')

        get_response = self.client.get(setup_url)
        post_response = self.client.post(setup_url, {
            'mode': 'hvh',
            'p1_symbol': 'X',
            'p2_symbol': 'O',
        })

        self.assertRedirects(get_response, f"{reverse('accounts:login')}?next={setup_url}")
        self.assertRedirects(post_response, f"{reverse('accounts:login')}?next={setup_url}")
        self.assertFalse(Game.objects.exists())

    def test_all_game_endpoints_require_login(self):
        game = Game.objects.create(
            owner=self.user,
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        endpoints = (
            ('play', 'get'),
            ('state', 'get'),
            ('move', 'post'),
            ('ai_move', 'post'),
            ('rematch', 'post'),
        )

        for name, method in endpoints:
            with self.subTest(endpoint=name):
                url = reverse(name, args=[game.pk])
                response = getattr(self.client, method)(
                    url,
                    data='{}' if method == 'post' else None,
                    content_type='application/json' if method == 'post' else None,
                )
                self.assertRedirects(response, f"{reverse('accounts:login')}?next={url}")

    def test_games_are_not_visible_to_other_users(self):
        game = Game.objects.create(
            owner=self.user,
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        self.client.force_login(User.objects.create_user(username='other', password='A-strong-pass-284!'))

        response = self.client.get(reverse('play', args=[game.pk]))

        self.assertEqual(response.status_code, 404)

    def test_ownerless_games_are_not_visible(self):
        game = Game.objects.create(
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        self.client.force_login(self.user)

        response = self.client.get(reverse('play', args=[game.pk]))

        self.assertEqual(response.status_code, 404)

    def test_owner_can_open_game_and_read_its_state(self):
        game = Game.objects.create(
            owner=self.user,
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        self.client.force_login(self.user)

        page = self.client.get(reverse('play', args=[game.pk]))
        state = self.client.get(reverse('state', args=[game.pk]))

        self.assertEqual(page.status_code, 200)
        self.assertEqual(state.json()['board'], [0] * 9)

    def test_move_endpoint_rejects_malformed_json(self):
        game = Game.objects.create(
            owner=self.user,
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        self.client.force_login(self.user)

        response = self.client.post(
            reverse('move', args=[game.pk]),
            data='{not json',
            content_type='application/json',
        )

        self.assertEqual(response.status_code, 400)
        self.assertIn('error', json.loads(response.content))

    def test_game_move_keeps_csrf_protection(self):
        game = Game.objects.create(
            owner=self.user,
            player1_name='Player 1',
            player1_symbol='X',
            player2_name='Player 2',
            player2_symbol='O',
        )
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.user)
        url = reverse('move', args=[game.pk])

        denied = client.post(url, data=json.dumps({'cell': 0}), content_type='application/json')
        self.assertEqual(denied.status_code, 403)

        page = client.get(reverse('play', args=[game.pk]))
        csrf = re.search(rb'data-csrf="([^"]+)"', page.content)
        self.assertIsNotNone(csrf)
        accepted = client.post(
            url,
            data=json.dumps({'cell': 0}),
            content_type='application/json',
            HTTP_X_CSRFTOKEN=csrf.group(1).decode(),
        )

        self.assertEqual(accepted.status_code, 200)

    def test_history_requires_login(self):
        response = self.client.get(reverse('history'))

        self.assertRedirects(response, f"{reverse('accounts:login')}?next={reverse('history')}")
