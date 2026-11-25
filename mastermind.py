import random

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

    