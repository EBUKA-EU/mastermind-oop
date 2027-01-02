"""Play Mastermind in the terminal: the menu, keyboard input and messages."""

from __future__ import annotations

from game import Code, ComputerPlayer, Game, Player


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


def play(game: Game, player: Player) -> bool:
    """
    Run a complete game in the terminal.

    Obtain guesses from the player until the game is over,
    and display the feedback for each one.

    Args:
        game (Game): A game that has not finished yet.
        player (Player): Player responsible for making guesses.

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
    print(f"Code length: {game.code_length}")
    print(f"Maximum attempts allowed: {game.max_attempts}")

    while not game.is_finished:
        print(f"\nAttempt: {game.attempts_used + 1} / {game.max_attempts}")
        guess = player.make_guess(game.code_length)

        try:
            feedback = game.submit_guess(guess)
        except ValueError as e:
            print(f"\nInvalid guess: {e}")
            continue

        # Display guess and feedback
        print(f"\nYour guess: {' '.join(guess)}")
        print(feedback)
        print(f"Attempts remaining: {game.attempts_remaining}")

    if game.is_won:
        print("\nCongratulations! You cracked the code.")
        print(f"You won in {game.attempts_used} attempt(s)!")
    else:
        print("\nYou lose! Better luck next time.")
        print(f"The secret code was: {game.reveal_secret()}")

    return game.is_won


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

        play(Game(Code.random()), player)


def main() -> None:
    """Run the game and exit cleanly if the player interrupts it."""
    try:
        run_menu()
    except (KeyboardInterrupt, EOFError):
        # Ctrl+C or end of input, from the menu or during a game
        print("\n\nGame interrupted. Goodbye!")


if __name__ == "__main__":
    main()
