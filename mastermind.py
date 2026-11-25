import random
from dataclasses import dataclass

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