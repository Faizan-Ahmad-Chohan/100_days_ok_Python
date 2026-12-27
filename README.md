# 100 Days of Python

My journey through Angela Yu's **100 Days of Code: The Complete Python Pro Bootcamp**.
Each file is named by day and project, so I can find things again later.

## Progress

| Day | Project | What I practised |
|-----|---------|------------------|
| 1–2 | [Tip Calculator](day-01-02-tip-calculator.py) | input, float, f-strings |
| 2 | [Random Numbers](day-02-random-numbers.py) | random module, ranges |
| 3 | [Even/Odd Checker](day-03-even-odd-checker.py) | modulo, if/else |
| 3 | [Rollercoaster](day-03-rollercoaster.py) | nested conditionals |
| 3 | [Pizza Delivery](day-03-pizza-delivery.py) | conditionals, bill logic |
| 3 | [Treasure Island](day-03-treasure-island.py) | choose-your-own-adventure logic |
| 4 | [Rock Paper Scissors](day-04-rock-paper-scissors.py) | random choice, game logic |
| 5 | [Password Generator](day-05-password-generator.py) | loops, lists, shuffle |
| 7 | [Hangman](day-07-hangman.py) | loops, lists, ASCII art stages |
| 8 | [Caesar Cipher](day-08-caesar-cipher.py) | functions with inputs, shifting |
| 9 | [Blind Auction](day-09-blind-auction.py) | dictionaries |
| 10 | [Calculator](day-10-calculator.py) | functions with outputs, recursion |
| 10 | [Functions Practice](day-10-functions-practice.py) | function basics |
| 11 | [Blackjack](day-11-blackjack.py) | capstone: full game logic |
| 12 | [Number Guessing](day-12-number-guessing.py) | scope, difficulty levels |
| 14 | [Higher Lower](day-14-higher-lower.py) | dictionaries, game loop |
| 15 | [Coffee Machine](day-15-coffee-machine.py) | resources, money handling |
| 17 | [Follower Quiz](day-17-follower-quiz.py) | classes and objects |
| 18 | [Turtle Template](day-18-turtle-template.py) | turtle graphics setup |

## Projects

- [Neural Network from Scratch](projects/neural-network-from-scratch.py) — a pure-Python
  neural network (Linear, ReLU, Sequential, SoftmaxCrossEntropy, SGD) with an interactive
  Tkinter grid learner. No ML libraries for the core math.
- [Quiz Game](projects/quiz-game/) — OOP quiz with question model and quiz brain (in progress).
- [Linear Regression (first)](projects/linear-regression-first.py) — first scikit-learn model.

## Layout

- `day-XX-*.py` — one file per course day/project
- `assets/` — ASCII logos, word lists and game data used by the day files
- `projects/` — bigger standalone builds

## Run

```bash
python day-11-blackjack.py
```

Day files import from `assets/`, so run them from the repo root.
