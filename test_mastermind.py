"""Tests for playing Mastermind in the terminal."""

from unittest.mock import patch

import pytest

from game import Code, Game, Player
from mastermind import HumanPlayer, main, play


class ScriptedPlayer(Player):
    """Makes the given guesses in order."""

    def __init__(self, *guesses):
        self._guesses = iter(guesses)

    def make_guess(self, code_length):
        return next(self._guesses).split()


def make_game(secret, max_attempts):
    """Create a Game with a chosen secret."""
    return Game(Code(secret.split()), max_attempts)


def test_human_guess_is_normalized():
    with patch("builtins.input", return_value="RED  BLUE green YEllow"):
        guess = HumanPlayer().make_guess(4)

    assert guess == ["red", "blue", "green", "yellow"]


def test_win_after_invalid_guess(capsys):
    """An invalid guess is explained and does not use up an attempt."""
    game = make_game("red blue green yellow", max_attempts=5)
    player = ScriptedPlayer(
        "red blue", "red blue yellow green", "red blue green yellow"
    )

    assert play(game, player) is True

    output = capsys.readouterr().out
    assert "Invalid guess: Guess must contain exactly 4 colors" in output
    assert output.count("Attempt: 1 / 5") == 2
    assert "Exact matches: 2 | Misplaced matches: 2" in output
    assert "You won in 2 attempt(s)!" in output
    assert "The secret code was" not in output


def test_loss_shows_the_secret(capsys):
    game = make_game("red yellow red blue", max_attempts=2)
    player = ScriptedPlayer("red green blue white", "black green red blue")

    assert play(game, player) is False

    output = capsys.readouterr().out
    assert "Attempts remaining: 0" in output
    assert "The secret code was: red yellow red blue" in output


def test_menu_plays_a_computer_game_then_exits(capsys):
    with patch("builtins.input", side_effect=["9", "2", "3"]):
        main()

    output = capsys.readouterr().out
    assert "Invalid option" in output
    assert "WELCOME TO MASTERMIND" in output
    assert "Thanks for playing" in output


@pytest.mark.parametrize("interrupt", [KeyboardInterrupt, EOFError])
@pytest.mark.parametrize(
    "inputs_before",
    [
        pytest.param([], id="at-menu"),
        pytest.param(["1"], id="during-game"),
    ],
)
def test_interrupt_exits_cleanly(inputs_before, interrupt, capsys):
    with patch("builtins.input", side_effect=[*inputs_before, interrupt]):
        main()

    assert "Goodbye!" in capsys.readouterr().out
