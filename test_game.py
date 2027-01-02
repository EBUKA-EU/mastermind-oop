"""Tests for the rules of Mastermind."""

import pytest

from game import Code, ComputerPlayer, Feedback, Game


def make_code(secret):
    """Create a Code from space-separated colors."""
    return Code(secret.split())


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
        make_code("red blue green yellow").score(guess)


@pytest.mark.parametrize("secret", [[], None, "red", ["red", "purple"]])
def test_invalid_secret_is_rejected(secret):
    with pytest.raises(ValueError):
        Code(secret)


@pytest.mark.parametrize("length", [1, 4, 8])
def test_random_code_has_the_requested_length(length):
    code = Code.random(length)

    assert code.length == length
    assert all(color in Code.COLORS for color in code.reveal().split())


@pytest.mark.parametrize("length", [0, -1, 2.5, "4", True, None])
def test_invalid_code_length_is_rejected(length):
    with pytest.raises(ValueError):
        Code.random(length)


def test_invalid_color_message_names_color_and_options():
    with pytest.raises(ValueError) as error:
        make_code("red blue green yellow").score(["red", "blue", "green", "purple"])

    message = str(error.value)
    assert "purple" in message
    assert all(color in message for color in Code.COLORS)


@pytest.mark.parametrize("length", [4, 6, 8])
def test_computer_guess_is_valid(length):
    guess = ComputerPlayer().make_guess(length)

    assert isinstance(guess, list)
    assert len(guess) == length
    assert all(color in Code.COLORS for color in guess)


def test_new_game_uses_the_default_settings():
    game = Game(Code.random())

    assert game.code_length == 6
    assert game.max_attempts == game.attempts_remaining == 15
    assert game.attempts_used == 0
    assert game.history == ()
    assert not game.is_finished


@pytest.mark.parametrize("max_attempts", [0, -1, 2.5, "10", True, None])
def test_invalid_max_attempts_is_rejected(max_attempts):
    with pytest.raises(ValueError):
        Game(make_code("red blue"), max_attempts=max_attempts)


def test_valid_guesses_are_recorded():
    game = Game(make_code("red blue green yellow"), max_attempts=3)

    feedback = game.submit_guess(["red", "blue", "yellow", "green"])

    assert feedback == Feedback(2, 2)
    assert game.history == ((("red", "blue", "yellow", "green"), feedback),)
    assert game.attempts_used == 1
    assert game.attempts_remaining == 2
    assert not game.is_finished


def test_invalid_guess_does_not_use_an_attempt():
    game = Game(make_code("red blue green yellow"))

    with pytest.raises(ValueError):
        game.submit_guess(["red", "blue"])

    assert game.attempts_used == 0


def test_winning_on_the_last_attempt_counts_as_a_win():
    game = Game(make_code("red blue"), max_attempts=2)
    game.submit_guess(["blue", "red"])
    game.submit_guess(["red", "blue"])

    assert game.is_won
    assert game.is_finished


@pytest.mark.parametrize(
    "guess, won",
    [
        pytest.param(["red", "blue"], True, id="after-win"),
        pytest.param(["black", "black"], False, id="after-loss"),
    ],
)
def test_finished_game_reveals_the_secret_and_takes_no_more_guesses(guess, won):
    game = Game(make_code("red blue"), max_attempts=1)
    game.submit_guess(guess)

    assert game.is_won is won
    assert game.reveal_secret() == "red blue"
    with pytest.raises(RuntimeError):
        game.submit_guess(["red", "blue"])
    assert game.attempts_used == 1


def test_secret_is_hidden_during_the_game():
    with pytest.raises(RuntimeError):
        Game(make_code("red blue")).reveal_secret()
