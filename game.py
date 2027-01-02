"""The rules of Mastermind, without any input or output."""

from __future__ import annotations

import random
from abc import ABC, abstractmethod
from collections import Counter
from dataclasses import dataclass


class Code:
    """
    Represents a Mastermind secret code.

    Use Code(["red", "blue"]) to choose the secret, or Code.random(6)
    to have one generated.
    """
    COLORS = ("black", "white", "red", "blue", "green", "yellow")

    def __init__(self, secret: list[str] | tuple[str, ...]) -> None:
        """
        Initialize a secret code with the given colors.

        Args:
            secret (list or tuple): Lowercase color names, one for each peg

        Raises:
            ValueError: If the secret is empty or contains an
                unsupported color
        """
        if not isinstance(secret, (list, tuple)) or not secret:
            raise ValueError("Secret must be a list or tuple with at least one color")

        self._check_colors(secret)
        self._secret: tuple[str, ...] = tuple(secret)

    @classmethod
    def random(cls, length: int = 6) -> Code:
        """
        Generate a random secret code of the specified length.

        Args:
            length (int): Number of pegs in the secret code

        Returns:
            Code: A code with randomly selected colors

        Raises:
            ValueError: If the length is not a positive integer
        """

        if type(length) is not int or length <= 0:
            raise ValueError("Number of pegs must be a positive integer")

        return cls(random.choices(cls.COLORS, k=length))

    @classmethod
    def _check_colors(cls, colors: list[str] | tuple[str, ...]) -> None:
        """Raise a ValueError that names the first unsupported color."""
        for color in colors:
            if color not in cls.COLORS:
                raise ValueError(
                    f"{color!r} is not a valid color. "
                    f"Choose from: {', '.join(cls.COLORS)}"
                )

    def reveal(self) -> str:
        """Return a human-readable representation of the secret code.

        Intended for revealing the secret at the end of a game.

        Returns:
            str: The secret colors separated by spaces.
        """
        # Convert the secret tuple into a string
        return " ".join(self._secret)

    @property
    def length(self) -> int:
        """
        Return the number of pegs in the secret code

        Returns:
            int: The length of the secret code
        """
        return len(self._secret)

    def score(self, guess: list[str] | tuple[str, ...]) -> Feedback:
        """
        Evaluate a guess against the secret code.

        Count exact matches first, then count misplaced
        matches among the remaining pegs without counting
        any peg more than once.

        Args:
            guess (list or tuple): Sequence of lowercase
            color names representing the player's guess.

        Returns:
            Feedback: An object containing the exact and
                misplaced match counts.

        Raises:
            ValueError: If the guess has an incorrect length
            or contains an unsupported color.
        """
        # valid guess type
        if not isinstance(guess, (list, tuple)):
            raise ValueError("Guess must be a list or tuple containing colors")

        # Validate the length of the guess.
        if len(guess) != self.length:
            raise ValueError(f"Guess must contain exactly {self.length} colors")

        # Validate the colors in the guess.
        self._check_colors(guess)

        # Initialize the exact match counter
        # and two lists for unmatched pegs.
        exact = 0
        unmatched_secret = []
        unmatched_guess = []

        # Compare corresponding pegs
        # Count exact matches and store unmatched pegs
        for secret, code in zip(self._secret, guess):
            if secret == code:
                exact += 1
            else:
                unmatched_secret.append(secret)
                unmatched_guess.append(code)

        misplaced_match = Counter(unmatched_secret) & Counter(unmatched_guess)
        misplaced = sum(misplaced_match.values())

        return Feedback(exact, misplaced)


@dataclass(frozen=True)
class Feedback:
    """
    Represents the scoring result of a Mastermind guess.

    Attributes:
        exact (int): Number of correct colors in correct positions.
        misplaced (int): Number of correct colors in the wrong positions
    """
    exact: int
    misplaced: int

    def is_win(self, code_length: int) -> bool:
        """
        Determine whether the player has guessed the secret code.

        Args:
            code_length (int): Number of pegs in the secret code

        Returns:
            bool: True if all pegs match exactly, otherwise False
        """
        # Implement the win condition
        return code_length == self.exact

    def __str__(self) -> str:
        """ Return a human-readable representation of the feedback.

        Returns:
            str: A formatted description of the scoring result
        """
        return f"Exact matches: {self.exact} | Misplaced matches: {self.misplaced}"


class Player(ABC):
    """Defines a common interface for Mastermind players"""

    @abstractmethod
    def make_guess(self, code_length: int) -> list[str]:
        """Produce a guess for the secret code.

        Args:
            code_length (int): Required number of pegs.

        Returns:
            list[str]: A sequence of guessed colors.
        """
        pass


class ComputerPlayer(Player):
    """Represents a computer-controlled Mastermind player."""

    def make_guess(self, code_length: int) -> list[str]:
        """Generate a random Mastermind guess.

        Args:
            code_length (int): Required number of pegs.

        Returns:
            list[str]: Randomly selected colors.
        """
        # Generate random colors using original colors available
        guess = random.choices(Code.COLORS, k=code_length)

        return guess


class Game:
    """
    Applies the rules of one Mastermind game and tracks its state.

    It never prints or asks for input, so it works with any interface.
    """

    def __init__(self, code: Code, max_attempts: int = 15) -> None:
        """Initialize a new Mastermind game.

        Args:
            code (Code): The secret code to guess.
            max_attempts (int): Maximum number of valid guesses.

        Raises:
            ValueError: If maximum attempts is not a positive integer.
        """
        if type(max_attempts) is not int or max_attempts <= 0:
            raise ValueError("Maximum attempts must be a positive integer")

        self._code = code
        self._max_attempts = max_attempts
        self._history: list[tuple[tuple[str, ...], Feedback]] = []

    def submit_guess(self, guess: list[str] | tuple[str, ...]) -> Feedback:
        """
        Score a guess and record it as one attempt.

        Args:
            guess (list or tuple): Lowercase color names.

        Returns:
            Feedback: The exact and misplaced match counts.

        Raises:
            ValueError: If the guess is invalid. It does not use up
                an attempt.
            RuntimeError: If the game has already finished.
        """
        if self.is_finished:
            raise RuntimeError(
                "This game has already finished. Create a new Game to play again"
            )

        feedback = self._code.score(guess)
        self._history.append((tuple(guess), feedback))
        return feedback

    def reveal_secret(self) -> str:
        """
        Return the secret colors once the game is over.

        Returns:
            str: The secret colors separated by spaces.

        Raises:
            RuntimeError: If the game is still being played.
        """
        if not self.is_finished:
            raise RuntimeError("The secret stays hidden until the game is over")
        return self._code.reveal()

    @property
    def code_length(self) -> int:
        """Number of pegs in the secret code."""
        return self._code.length

    @property
    def max_attempts(self) -> int:
        """Maximum number of valid guesses."""
        return self._max_attempts

    @property
    def attempts_used(self) -> int:
        """Number of valid guesses already made."""
        return len(self._history)

    @property
    def attempts_remaining(self) -> int:
        """Number of valid guesses still available."""
        return self._max_attempts - self.attempts_used

    @property
    def history(self) -> tuple[tuple[tuple[str, ...], Feedback], ...]:
        """Every valid guess with its feedback, oldest first."""
        return tuple(self._history)

    @property
    def is_won(self) -> bool:
        """True if the last guess matched the secret code."""
        return bool(self._history) and self._history[-1][1].is_win(self.code_length)

    @property
    def is_finished(self) -> bool:
        """True if the game was won or no attempts remain."""
        return self.is_won or self.attempts_remaining == 0
