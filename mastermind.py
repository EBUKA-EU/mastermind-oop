import random
from dataclasses import dataclass
from collections import Counter
from abc import ABC, abstractmethod

from unittest.mock import patch
from contextlib import redirect_stdout
from io import StringIO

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

    def reveal(self):
        """Return a human-readable representation of the secret code.

        Intended for revealing the secret at the end of a game.

        Returns:
            str: The secret colors separated by spaces.
        """
        # Convert the secret tuple into a string
        return " ".join(self._secret)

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

class Player(ABC):
    """Defines a common interface for Mastermind players"""

    @abstractmethod
    def make_guess(self, code_length):
        """Produce a guess for the secret code.

        Args:
            code_length (int): Required number of pegs.

        Returns:
            list[str]: A sequence of guessed colors.
        """
        pass

class HumanPlayer(Player):
    """Represents a human-controlled Mastermind player"""

    def make_guess(self, code_length):
        """Read and normalize a guess from keyboard input.

        Args:
            code_length (int): Required number of pegs.

        Returns:
            list[str]: Lowercase color names entered by the player.
        """
        # Prompt the player to enter a guess
        guess = input(f"Enter {code_length} colors seperated by spaces: ")

        # Convert and split into individual colors
        cleaned_guess = guess.lower().split()

        return cleaned_guess

class ComputerPlayer(Player):
    """Represents a computer-controlled Mastermind player."""

    def make_guess(self, code_length):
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

    def __init__(self, player, code_length=6, max_attempts=15):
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
        self._history = []

    def play(self):
        """
        Run a complete mastermind game

        Obtain guesses from the player, validate and score
        them, record valid attempts and display feedback.

        Invalid guesses do not consume attempts.

        Returns:
            bool: True if the player wins, otherwise False.
        """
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
            print(f"\nAttempt: {self.attempts_used + 1}  / {self._max_attempts}")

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
                print("\nCongratulations! You cracked the code.")
                print(f"You won in {self.attempts_used} attemp(s)!")
                return True

        # Display a message if player runs out of attempts
        print("\nYou lose! Better luck next time.")
        print(f"The secret code was: {self._code.reveal()}")

        return False


    @property
    def attempts_remaining(self):
        """Return the number of valid attempts still available.

        Returns:
            int: Number of remaining attempts.
        """
        return (self._max_attempts - self._attempts_used)
    

    @property
    def attempts_used(self):
        """Return the number of valid guesses already made.

        Returns:
            int: Number of attempts used.
        """
        return self._attempts_used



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
        except ValueError:
            pass
        else:
            raise AssertionError(f"Invalid guess accepted: {guess!r}")

    print("All validation tests passed!")

def test_players():
    """ Verify human and computer guess generation."""
    human = HumanPlayer()
    computer = ComputerPlayer()

    # Test human input normalization
    with patch("builtins.input", return_value ="RED  BLUE green YEllow"):
        guess = human.make_guess(4)

        assert guess == ["red", "blue", "green", "yellow"]

    # Test computer guess generation
    for length in [4, 6, 8]:
        guess = computer.make_guess(length)

        assert len(guess) == length
        assert isinstance(guess, list)
        assert all(color in Code.COLORS for color in guess)

    # Test polymorphism
    players = [human, computer]

    with patch("builtins.input", return_value="red blue green yellow"):
        for player in players:
            guess = player.make_guess(4)
            assert len(guess) == 4

    print("All player tests passed!")

def test_game_initialization():
    """Verify game configuration and initial state"""
    game1 = Game(HumanPlayer())

    assert game1.attempts_remaining == 15
    assert game1.attempts_used == 0

    game2 = Game(ComputerPlayer(), code_length=4, max_attempts=10)
    assert game2.attempts_remaining == 10
    assert game2.attempts_used == 0

    for invalid_attempt in [0, -1, 2.5, "10", True, None]:
        try:
            Game(HumanPlayer(), max_attempts=invalid_attempt)
        except ValueError:
            pass
        else:
            raise AssertionError(f"Invalid attempt limit: {invalid_attempt!r}")

    with patch("random.choices", return_value=["red"] * 4) as mock_choices:
        game = Game(HumanPlayer(), code_length=4)

        mock_choices.assert_called_once_with(
            Code.COLORS,
            k=4
        )



    print("All game initialization tests passed!")

def test_game_win():
    """Verify a successful game and invalid guess recovery.

    Simulate an invalid guess followed by two valid guesses.
    Confirm that invalid input does not consume an attempt
    and that the game terminates when the secret is guessed.
    """

    with patch("random.choices", return_value=[
        "red", "blue", "green", "yellow"
    ]):
        game = Game(
            HumanPlayer(),
            code_length=4,
            max_attempts=5
        )

    with patch("builtins.input", side_effect=[
        "red blue",
        "red blue yellow green",
        "red blue green yellow"
    ]):
        result = game.play()

    assert result is True
    assert game.attempts_used == 2
    assert game.attempts_remaining == 3

    print("Game win test passed!")

def test_game_loss():
    """Verify that a game ends when all attempts are exhausted.

    Confirm that play() returns False, all available
    attempts are consumed and no attempts remain.
    """
    with patch("random.choices", return_value=["red", "yellow", "red", "blue"]):
        game = Game(HumanPlayer(), code_length=4, max_attempts=2)

    with patch("builtins.input", side_effect=["red green blue white", "black green red blue"]):
        result = game.play()

    assert result is False
    assert game.attempts_used == 2
    assert game.attempts_remaining == 0

    print("Game loss test passed!")

def test_computer_game():
    """Verify that Game works with an automatic player."""

    # Generate a predetermined secret.
    with patch("random.choices", return_value=[
        "red", "blue", "green", "yellow"
    ]):
        game = Game(
            ComputerPlayer(),
            code_length=4,
            max_attempts=5
        )

    # Simulate successive computer guesses.
    with patch("random.choices", side_effect=[
        ["red", "blue", "yellow", "green"],
        ["red", "blue", "green", "yellow"]
    ]):
        result = game.play()

    assert result is True
    assert game.attempts_used == 2
    assert game.attempts_remaining == 3

    print("Computer game test passed!")


def main():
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
            player = HumanPlayer()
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

if __name__ == "__main__":
    test_scoring()
    test_invalid_guesses()
    test_players()
    test_game_initialization()

    # Run integration tests without displaying gameplay
    with redirect_stdout(StringIO()):
        test_game_win()
        test_game_loss()
        test_computer_game()

    print("\nAll Mastermind tests passed successfully!")

    # Launch the application
    main()
