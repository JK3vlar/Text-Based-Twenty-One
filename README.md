# Text-Based Twenty One

A terminal card game where blackjack meets a saw blade. You and an AI opponent sit at opposite ends, and every round you win pushes the saw closer to them. Trump cards let you bend the rules along the way.

Written in Python with no third-party dependencies. Inspired by [♠ Twenty One by Worst. experience](https://www.roblox.com/games/16446180574/Twenty-One) on Roblox.

## Features

- Blackjack-style rounds with rising stakes
- 25 trump cards that change the goal, the bet, or either hand
- Five AI opponent versions, from very simple to combo-playing
- An opponent with moods that shift during the match, which you can try to read by glancing at them
- Built-in tutorial in English and German
- Colored terminal output, custom opponent names and end-of-game statistics

## Requirements

- **Python 3.12 or newer**
- A terminal with ANSI color and Unicode support (Windows Terminal, or most Linux and macOS terminals)

## Getting started

Download or clone this repository, open a terminal in the folder containing `main.py`, and run:

```bash
python main.py
```

On Linux and macOS you may need `python3` instead.

From the main menu, start a new game, then pick a difficulty, your name, your opponent's name and your color.

## How to play

Each round works like a hand of blackjack. You both start with two cards, one of them hidden, and take turns hitting or passing. Whoever is closer to the goal (21 by default) without going over wins the round.

- The deck holds one each of the cards **1 to 11**. An 11 counts as 1 if it would otherwise put you over the goal.
- The saw starts at position **8**, between you (**0**) and your opponent (**16**).
- The winner pushes the saw toward the loser by the current **bet**, which starts each round equal to the round number.
- A tie, or both players busting, leaves the saw where it is.
- The round ends once both players pass in a row.
- The game ends when the saw reaches a player.

### Controls

Type the number or the word on your turn.

| Input | Action |
| --- | --- |
| `1` / `hit` | Draw a card |
| `2` / `pass` | End your turn without drawing |
| `3` / `info` | Show cards, goal, bet, saw position and active trumps |
| `4` / `trumps` | Play a trump card (does not end your turn) |
| `5` / `glance` | Try to read your opponent's mood (once per turn) |
| `6` / `htp` | Open the tutorial |
| `7` / `extra` | List extra commands |

Two extra commands are useful in normal play: `bot sleep` toggles the opponent's thinking delay, and `add name <name>` adds a name to the random opponent pool.

## Trump cards

You get no trumps at the start of round 1, one in round 2, and two in every round after that. Each card you draw by hitting also has about a 1 in 3 chance of giving you a trump.

<details>
<summary><b>Show all 25 trump cards</b></summary>

| Trump | Effect |
| --- | --- |
| 2-Card to 7-Card (six cards) | Take that specific card, if it is still in the deck |
| Go for 17 / 24 / 27 (three cards) | Change the goal |
| Once-Up / Twice-Up | Raise the bet by 1 / 2 |
| Shield / Shield+ | Lower the bet by 1 / 2 |
| Bless | Protects you from the saw if you lose the round |
| Bloodshed | Destroy the latest active trump and raise the bet by 1 |
| Destroy | Destroy the latest active trump |
| Reincarnation | Destroy the latest active trump and draw a new trump |
| Hush | Draw a hidden card |
| Perfect Draw | Draw exactly the card that reaches the goal, if available |
| Refresh | Return your cards to the deck and draw two new ones |
| Remove | Return your opponent's last card to the deck |
| Return | Return your own last card to the deck |
| Exchange | Swap your latest card with your opponent's |
| Disservice | Force your opponent to draw a card |
| Friendship | Both players draw two trumps |

</details>

## Opponent versions

| Version | Behavior |
| --- | --- |
| 1 | Simple hit-or-pass rule, no emotions, no trumps |
| 2 | Adds emotions and basic trump use |
| 3 | Scores hitting against passing, with advanced trump use |
| 4 | Also simulates what each choice leads to |
| 5 | Also plays trump combinations (default) |

## Customizing opponent names

If you leave the opponent's name empty, one is picked at random from the files in `name_files/`:

- `standard.txt` holds the default names.
- `custom.txt` is for your own, one per line.

## Debug mode

Entering `root` as your player name reveals hidden information and unlocks the `snap` and `give` commands. It is meant for testing, and using it spoils the game.

## Project structure

```
.
├── main.py        # Game logic and AI
├── htp.py         # Tutorial menu
├── htp_files/     # Tutorial texts (EN and DE)
└── name_files/    # Opponent name lists
```

## Credits

Created by **JK**. Inspired by [♠ Twenty One by Worst. experience](https://www.roblox.com/games/16446180574/Twenty-One).

© 2026 JK
