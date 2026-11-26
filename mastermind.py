import random
from dataclasses import dataclass
from collections import Counter
from unittest.mock import patch

class Code:
    """
    Represents a randomly generated Mastermind secret code.
    """
    COLORS = ("black", "white", "red", "blue", "green", "yellow")

    def __init__(self, length=6):
        """ 
        Initialize a secret code of the sepecified length
        
        Args:
            length(int): Number of pegs in the secret code

        Raises:
            ValueError: If the length is not a positive integer
        """

        if type(length) is not int or length <= 0:
            raise ValueError("Number of pegs must be a positive integer")

        colors = random.choices(self.COLORS, k=length)
        self._secret = tuple(colors)

    @property
    def length(self):
        """
        Return the number of pegs in th secret code

        Returns:
            int: The length of thr secret code
        """  
        return len(self._secret)

    def score(self, guess):
        """
        Evaluate a guess against the secret code.

        Count exact matches first, then count misplaced
        matches among the remaining pegs without counting
        any peg more than once.

        Args:
            guess (list or tuple): Sequence of lowercase
            colour names representing the player's guess.

        Returns:
            Feedback: An object containing the exact and
                misplaced match counts.

        Raises:
            ValueError: If the guess has an incorrect length
            or contains an unsupported colour.
        """
        # valid guess type
        if not isinstance(guess, (list, tuple)):
            raise ValueError("Guess must be a list or tuple containing colors")
        
        # Validate the length of the guess.
        if len(guess) != self.length:
            raise ValueError(f"Guess must contain exactly {self.length} colors")

        # Validate the colours in the guess.
        for color in guess:
            if color not in self.COLORS:
                raise ValueError("Colors not in the range of originally specified colors")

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

    def is_win(self, code_length):
        """
        Determine whether the player has guessed the secret code.

        Args:
            code_length (int): Number of pegs in the secrete code

        Returns:
            bool: True if all pegs match exactly, otherwise False
        """
        # Implement the win condition
        return code_length == self.exact

    def __str__(self):
        """ Return a human-readable representation of the feedback.
        
        Returns:
            str: A formatted description of the scoring result
        """
        return f"Exact matches: {self.exact} | Misplaced matches: {self.misplaced}"


def test_scoring():
    """Test the Mastermind scoring algorithm using predetermined secrets.

    Verify exact matches, misplaced matches, repeated
    colors, configurable lengths and unmatched guesses.

    Raises:
        AssertionError: If any scoring result is incorrect.
    """
    # Test 1:
    with patch("random.choices", return_value=["red", "blue", "green", "yellow", "white", "white"]):
        code = Code()

    guess = ["red", "yellow", "black", "green", "white", "white"]

    assert code.score(guess) == Feedback(3, 2)

    # Test 2: All Exact matches(6 pegs)
    with patch("random.choices", return_value=["red", "blue", "green", "yellow", "white", "red"]):
        code = Code()
        guess = ["red", "blue", "green", "yellow", "white", "red"]
        assert code.score(guess) == Feedback(6, 0)

    # Test 3: No matching colors (4 pegs)
    with patch("random.choices", return_value=["red", "blue", "green", "yellow"]):
        code = Code(4)
        assert code.score(["black", "black", "white", "white"]) == Feedback(0, 0)

    # Test 4: Repeated colors with excess guesses (4 pegs)
    with patch("random.choices", return_value=["red", "red", "blue", "green"]):
        code = Code(4)
        assert code.score(["blue", "red", "red", "red"]) == Feedback(1, 2)

    # Test 5: Repeated colors with all misplaced (4 pegs)
    with patch("random.choices", return_value=["red", "red", "blue", "blue"]):
        code = Code(4)
        assert code.score(["blue", "blue", "red", "red"]) == Feedback(0, 4)

    # Test 6: Prevent double counting (4 pegs)
    # Secret has 1 red; guess puts red in exact slot 0 and also repeats red in slot 1
    with patch("random.choices", return_value=["red", "blue", "green", "yellow"]):
        code = Code(4)
        assert code.score(["red", "red", "red", "red"]) == Feedback(1, 0)


    print("All scoring test passed!")

def test_invalid_guesses():
    """
    Verify that invalid Mastermind guesses raise ValueError.

    Test incorrect lengths, unsupported colors,
    empty guesses and unsupported data types.

    Raises:
        AssertionError: If an invalid guess is accepted.
    """
    code = Code(4)

    invalid_guesses = [
        ["red", "blue"],
        ["red", "blue", "green", "purple"],
        [],
        None,
        "red blue green yellow",
        ["red"] * 5
    ]

    for guess in invalid_guesses:
        try:
            code.score(guess)
        except ValueError as e:
            print(f"Error: {e}")
        else:
            raise AssertionError(f"Invalid guess accepted: {guess!r}")

    print("All validation tests passed!")


if __name__ == "__main__":
    test_scoring()
    test_invalid_guesses()


import inspect

print(inspect.signature(Code))
print(inspect.signature(Feedback))