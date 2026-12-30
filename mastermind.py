from __future__ import annotations

import random
from dataclasses import dataclass
from collections import Counter
from abc import ABC, abstractmethod

class Code:
    """
    Represents a randomly generated Mastermind secret code.
    """
    COLORS = ("black", "white", "red", "blue", "green", "yellow")

    def __init__(self, length: int = 6) -> None:
        """ 
        Initialize a secret code of the specified length.
        
        Args:
            length(int): Number of pegs in the secret code

        Raises:
            ValueError: If the length is not a positive integer
        """

        if type(length) is not int or length <= 0:
            raise ValueError("Number of pegs must be a positive integer")

        colors = random.choices(self.COLORS, k=length)
        self._secret: tuple[str, ...] = tuple(colors)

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
        for color in guess:
            if color not in self.COLORS:
                raise ValueError(
                    f"{color!r} is not a valid color. "
                    f"Choose from: {', '.join(self.COLORS)}"
                )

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

class HumanPlayer(Player):
    """Represents a human-controlled Mastermind player"""

    def make_guess(self, code_length: int) -> list[str]:
        """Read and normalize a guess from keyboard input.

        Args:
            code_length (int): Required number of pegs.

        Returns:
            list[str]: Lowercase color names entered by the player.
        """
        # Prompt the player to enter a guess
        guess = input(f"Enter {code_length} colors separated by spaces: ")

        # Convert and split into individual colors
        cleaned_guess = guess.lower().split()

        return cleaned_guess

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
    """Coordinates a Mastermind game and manages its state"""

    def __init__(self, player: Player, code_length: int = 6, max_attempts: int = 15) -> None:
        """Initialize a new Mastermind game.

        Args:
            player (Player): Player responsible for making guesses.
            code_length (int): Number of pegs in the secret code.
            max_attempts (int): Maximum number of valid guesses.

        Raises:
            ValueError: If code length or maximum attempts
                is not a positive integer.
        """
        # Validate maximum number of attempts
        if type(max_attempts) is not int or max_attempts <= 0:
            raise ValueError("Maximum attempts must be a positive integer")

        self._max_attempts = max_attempts

        # Create a Code object
        self._code = Code(code_length)

        # Store the supplied player object
        self._player = player

        # Initialize attempts used
        self._attempts_used = 0

        # Initialize guess history
        self._history: list[tuple[tuple[str, ...], Feedback]] = []

        # Track whether the game has been won or lost
        self._finished = False

    def play(self) -> bool:
        """
        Run a complete mastermind game

        Obtain guesses from the player, validate and score
        them, record valid attempts and display feedback.

        Invalid guesses do not consume attempts.

        Returns:
            bool: True if the player wins, otherwise False.

        Raises:
            RuntimeError: If the game has already finished.
        """
        if self._finished:
            raise RuntimeError("This game has already finished. Create a new Game to play again")

        # Display a welcome message
        print("\n" + "=" * 20)
        print("WELCOME TO MASTERMIND")
        print("=" * 20)

        # Display available colors, code length and maximum attempts
        print(f"\nAvailable Colors: {', '.join(Code.COLORS)}")
        print("Colors may repeat")
        print(f"Code length: {self._code.length}")
        print(f"Maximum attempts allowed: {self._max_attempts}")

        # Set a loop to run as long as attempts remain
        while self.attempts_remaining > 0:
            # Display current attempt number
            print(f"\nAttempt: {self.attempts_used + 1} / {self._max_attempts}")

            # Obtain a guess from the player
            guess = self._player.make_guess(self._code.length)

            # Score the guess
            try:
                feedback = self._code.score(guess=guess)
            except ValueError as e:
                print(f"\nInvalid guess: {e}")
                continue

            # Increment attempts used
            self._attempts_used += 1

            # Store the guess and feedback history
            self._history.append((tuple(guess), feedback))

            # Display guess and feedback
            print(f"\nYour guess: {' '.join(guess)}")
            print(feedback)
            print(f"Attempts remaining: {self.attempts_remaining}")

            if feedback.is_win(self._code.length):
                self._finished = True
                print("\nCongratulations! You cracked the code.")
                print(f"You won in {self.attempts_used} attempt(s)!")
                return True

        # Display a message if player runs out of attempts
        self._finished = True
        print("\nYou lose! Better luck next time.")
        print(f"The secret code was: {self._code.reveal()}")

        return False


    @property
    def attempts_remaining(self) -> int:
        """Return the number of valid attempts still available.

        Returns:
            int: Number of remaining attempts.
        """
        return (self._max_attempts - self._attempts_used)
    

    @property
    def attempts_used(self) -> int:
        """Return the number of valid guesses already made.

        Returns:
            int: Number of attempts used.
        """
        return self._attempts_used



def run_menu() -> None:
    """Display the game menu and launch the selected player mode."""

    while True:
        print("\n" + "=" * 40)
        print(" " * 10 +"MASTERMIND - MAIN MENU")
        print("=" * 40)

        print("1. Play as a human")
        print("2. Watch the computer play")
        print("3. Exit")

        choice = input("Select an option: ").strip()

        if choice == "1":
            player: Player = HumanPlayer()
        elif choice == "2":
            player = ComputerPlayer()
        elif choice == "3":
            print("Thanks for playing Mastermind!")
            break
        else:
            print("Invalid option. Please select 1, 2 or 3.")
            continue

        game = Game(player)
        game.play()

def main() -> None:
    """Run the game and exit cleanly if the player interrupts it."""
    try:
        run_menu()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or end of input, from the menu or during a game
        print("\n\nGame interrupted. Goodbye!")

if __name__ == "__main__":
    main()
