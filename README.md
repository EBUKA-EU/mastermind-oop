# Mastermind

A Mastermind code-breaking game for the terminal, written in Python with an object-oriented design and automated tests.

The game picks a secret sequence of 6 colors. You have 15 attempts to work it out, using the feedback you get after each guess.

## Features

- Play it yourself, or watch the computer guess
- Correct scoring when colors repeat in the secret or the guess
- Invalid guesses are explained and don't use up an attempt
- No third-party packages needed to play

## Getting started

You need Python 3. The project was developed and tested with Python 3.14.

```
git clone https://github.com/EBUKA-EU/mastermind-oop.git
cd mastermind-oop
python mastermind.py
```

## How to play

Choose an option from the menu, then type 6 colors separated by spaces. The colors are black, white, red, blue, green and yellow. Colors can repeat, and capital letters don't matter.

After each guess, you see:

- **Exact matches:** the right color in the right position
- **Misplaced matches:** the right color in the wrong position

Part of a game:

```
Attempt: 1 / 15
Enter 6 colors separated by spaces: red red blue blue green pink

Invalid guess: 'pink' is not a valid color. Choose from: black, white, red, blue, green, yellow

Attempt: 1 / 15
Enter 6 colors separated by spaces: red red blue blue green green

Your guess: red red blue blue green green
Exact matches: 1 | Misplaced matches: 3
Attempts remaining: 14
```

Press Ctrl+C to quit at any time.

## Design

| Class | Responsibility |
|---|---|
| `Code` | Generates and holds the secret, validates guesses and scores them |
| `Feedback` | Immutable result of a guess: exact and misplaced matches |
| `Player` | Abstract base class that defines `make_guess()` |
| `HumanPlayer` | Reads a guess from the keyboard |
| `ComputerPlayer` | Generates a random guess |
| `Game` | Runs the game and tracks attempts and history |

`Game` is given a `Player` and only relies on `make_guess()`, so a new kind of player can be added without changing the game loop.

The original design sketch is in [docs/class_diagram.drawio](docs/class_diagram.drawio), which opens in [draw.io](https://app.diagrams.net).

### How scoring works

Repeated colors are the tricky part, because no peg may be counted twice. Scoring takes two passes:

1. Count the exact matches and set those pegs aside.
2. Count the colors that the remaining pegs have in common.

For example, with 4 pegs:

| Position | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| Secret | red | **red** | blue | green |
| Guess | blue | **red** | red | red |

Position 2 is an exact match. The remaining pegs share one blue and one red, so the result is 1 exact and 2 misplaced. The guess's last red scores nothing, because the secret has only two reds.

## Tests

The tests use [pytest](https://docs.pytest.org):

```
python -m pip install pytest
python -m pytest
```

They cover scoring with repeated colors, invalid input, both player types, wins and losses, finished games and interrupted games.

## Project structure

```
mastermind.py                Game classes and menu
test_mastermind.py           Tests
docs/class_diagram.drawio    Design sketch
```

## Limitations

- The computer guesses at random and doesn't learn from feedback, so it almost never wins.
- The menu always uses 6 pegs and 15 attempts. Other values can be set in code, for example `Game(HumanPlayer(), code_length=4, max_attempts=10)`.
