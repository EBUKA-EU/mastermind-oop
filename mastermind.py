import random
from dataclasses import dataclass
from collections import Counter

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
        unmatched_guest = []

        # Compare corresponding pegs 
        # Count exact matches and store unmatched pegs
        for secret, code in zip(self._secret, guess):
            if secret == code:
                exact += 1
            else:
                unmatched_secret.append(secret)
                unmatched_guest.append(code)

        misplaced_match = Counter(unmatched_secret) & Counter(unmatched_guest)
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

    from unittest.mock import patch
