"""Tests for the Mastermind game."""

from unittest.mock import patch

import pytest

from mastermind import Code, ComputerPlayer, Feedback, Game, HumanPlayer, main


def make_code(secret):
    """Create a Code whose secret is the given space-separated colors."""
    colors = secret.split()
    with patch("random.choices", return_value=colors):
        return Code(len(colors))


def make_game(player, secret, max_attempts):
    """Create a Game with a predetermined secret."""
    colors = secret.split()
    with patch("random.choices", return_value=colors):
        return Game(player, code_length=len(colors), max_attempts=max_attempts)


@pytest.mark.parametrize(
    "secret, guess, expected",
    [
        pytest.param(
            "red blue green yellow white white",
            "red yellow black green white white",
            Feedback(3, 2),
            id="exact-and-misplaced",
        ),
        pytest.param(
            "red blue green yellow white red",
            "red blue green yellow white red",
            Feedback(6, 0),
            id="all-exact",
        ),
        pytest.param(
            "red blue green yellow",
            "black black white white",
            Feedback(0, 0),
            id="no-matches",
        ),
        pytest.param(
            "red red blue green",
            "blue red red red",
            Feedback(1, 2),
            id="more-repeats-in-guess-than-secret",
        ),
        pytest.param(
            "red red blue blue",
            "blue blue red red",
            Feedback(0, 4),
            id="repeated-colors-all-misplaced",
        ),
        pytest.param(
            "red blue green yellow",
            "red red red red",
            Feedback(1, 0),
            id="exact-peg-not-counted-twice",
        ),
    ],
)
def test_scoring(secret, guess, expected):
    assert make_code(secret).score(guess.split()) == expected


@pytest.mark.parametrize(
    "guess",
    [
        pytest.param(["red", "blue"], id="too-short"),
        pytest.param(["red"] * 5, id="too-long"),
        pytest.param([], id="empty"),
        pytest.param(["red", "blue", "green", "purple"], id="unknown-color"),
        pytest.param(None, id="none"),
        pytest.param("red blue green yellow", id="string"),
    ],
)
def test_invalid_guess_is_rejected(guess):
    with pytest.raises(ValueError):
        Code(4).score(guess)


def test_human_guess_is_normalized():
    with patch("builtins.input", return_value="RED  BLUE green YEllow"):
        guess = HumanPlayer().make_guess(4)

    assert guess == ["red", "blue", "green", "yellow"]


@pytest.mark.parametrize("length", [4, 6, 8])
def test_computer_guess_is_valid(length):
    guess = ComputerPlayer().make_guess(length)

    assert isinstance(guess, list)
    assert len(guess) == length
    assert all(color in Code.COLORS for color in guess)


def test_game_default_settings():
    game = Game(HumanPlayer())

    assert game.attempts_remaining == 15
    assert game.attempts_used == 0


def test_game_custom_settings():
    with patch("random.choices", return_value=["red"] * 4) as mock_choices:
        game = Game(ComputerPlayer(), code_length=4, max_attempts=10)

    mock_choices.assert_called_once_with(Code.COLORS, k=4)
    assert game.attempts_remaining == 10
    assert game.attempts_used == 0


@pytest.mark.parametrize("max_attempts", [0, -1, 2.5, "10", True, None])
def test_invalid_max_attempts_is_rejected(max_attempts):
    with pytest.raises(ValueError):
        Game(HumanPlayer(), max_attempts=max_attempts)


def test_game_win_after_invalid_guess():
    """An invalid guess is rejected without consuming an attempt."""
    game = make_game(HumanPlayer(), "red blue green yellow", max_attempts=5)
    guesses = ["red blue", "red blue yellow green", "red blue green yellow"]

    with patch("builtins.input", side_effect=guesses):
        assert game.play() is True

    assert game.attempts_used == 2
    assert game.attempts_remaining == 3


def test_game_loss():
    game = make_game(HumanPlayer(), "red yellow red blue", max_attempts=2)
    guesses = ["red green blue white", "black green red blue"]

    with patch("builtins.input", side_effect=guesses):
        assert game.play() is False

    assert game.attempts_used == 2
    assert game.attempts_remaining == 0


def test_computer_game():
    game = make_game(ComputerPlayer(), "red blue green yellow", max_attempts=5)
    guesses = [
        ["red", "blue", "yellow", "green"],
        ["red", "blue", "green", "yellow"],
    ]

    with patch("random.choices", side_effect=guesses):
        assert game.play() is True

    assert game.attempts_used == 2
    assert game.attempts_remaining == 3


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


@pytest.mark.parametrize(
    "guess, won, attempts_used",
    [
        pytest.param("red blue green yellow", True, 1, id="after-win"),
        pytest.param("black black black black", False, 3, id="after-loss"),
    ],
)
def test_finished_game_cannot_be_replayed(guess, won, attempts_used):
    game = make_game(HumanPlayer(), "red blue green yellow", max_attempts=3)

    with patch("builtins.input", return_value=guess):
        assert game.play() is won

        with pytest.raises(RuntimeError):
            game.play()

    assert game.attempts_used == attempts_used


def test_invalid_color_message_names_color_and_options():
    with pytest.raises(ValueError) as error:
        Code(4).score(["red", "blue", "green", "purple"])

    message = str(error.value)
    assert "purple" in message
    assert all(color in message for color in Code.COLORS)
