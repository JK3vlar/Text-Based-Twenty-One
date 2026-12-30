# ?MODULES
from __future__ import annotations

import os
import pathlib
import random as r
from copy import deepcopy
from enum import Enum, auto
from pprint import pprint
from subprocess import run
from sys import exit, stdout
from time import sleep
from typing import Any

try:
    import htp
except ModuleNotFoundError:
    print("The file 'htp' is missing.")

# ----------------------------------------------------------------------------------------------------------------------

# ?PROPERTY
PROPERTY_PROJECT_NAME = "Text-Based Twenty One"
PROPERTY_CREATOR = "JK"
PROPERTY_COPYRIGHT = 2026
PROPERTY_INSPIRATION = "♠ Twenty One by Worst. experience"
PROPERTY_INSPIRATION_LINK = "https://www.roblox.com/games/16446180574/Twenty-One"


# ----------------------------------------------------------------------------------------------------------------------

# func for clearing the console
def clearScreen() -> None:
    if stdout.isatty():
        run("cls" if os.name == "nt" else "clear", shell=True)
    else:
        print("\n" * 100)


# func for moving cursor up
def moveCursorUp(lines: int):
    print(f"\033[{lines}A", end="")


# -----------------------------------------------------------------------------------------------------------------------

# ?COLOR
class Color:
    def __init__(self, name: str, color: str) -> None:
        self.name = name
        self.color = color

    def __add__(self, other):
        if not isinstance(other, Color):
            raise TypeError(f"Cannot combine Color with {type(other).__name__}")
        return Color(f"{self.name}+{other.name}", self.color + other.color)


RED = Color("Red", "\033[31m")
GREEN = Color("Green", "\033[32m")
YELLOW = Color("Yellow", "\033[33m")
BLUE = Color("Blue", "\033[34m")
CYAN = Color("Cyan", "\033[36m")
WHITE = Color("White", "\033[37m")
BLACK = Color("Black", "\033[30m")
MAGENTA = Color("Magenta", "\033[35m")
GOLD = Color("Gold", "\033[38;2;212;175;55m")

B_BLACK = Color("Bright Black", "\033[90m")
B_RED = Color("Bright Red", "\033[91m")
B_GREEN = Color("Bright Green", "\033[92m")
B_YELLOW = Color("Bright Yellow", "\033[93m")
B_BLUE = Color("Bright Blue", "\033[94m")
B_MAGENTA = Color("Bright Magenta", "\033[95m")
B_CYAN = Color("Bright Cyan", "\033[96m")
B_WHITE = Color("Bright White", "\033[97m")
# TEXT STYLING
BOLD = Color("Bold", "\033[1m")
UNDERLINE = Color("Underline", "\033[4m")
STRIKETHROUGH = Color("Strikethrough", "\033[9m")
ITALIC = Color("Italic", "\033[3m")
REVERSE = Color("Reverse", "\033[7m")
# RESET
RESET = "\033[0m"

# without gold and black, because gold is special and black is invisible in most terminals
custom_colors: list[Color] = [RED, GREEN, YELLOW, BLUE, CYAN, WHITE, MAGENTA, B_RED, B_BLACK, B_BLUE, B_CYAN, B_GREEN,
                              B_WHITE, B_YELLOW, B_MAGENTA]


# func for the colors
def colored(text: str, color: Color) -> str:
    return f"{color.color}{text}{RESET}"


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------

# ! MENU
def main_menu() -> None:
    while True:
        print(colored(f"{"*°" * 5} Twenty one. {"°*" * 5}", RED + BOLD))
        print()
        print(colored("MAIN MENU:", BOLD + UNDERLINE + REVERSE))
        print()
        print(f"① {colored("NEW GAME", UNDERLINE)}")
        print()
        print(f"② {colored("HOW TO PLAY", UNDERLINE)}")
        print()
        print(f"③ {colored("CREDITS", UNDERLINE)}")
        print()
        print(f"④ {colored("QUIT", UNDERLINE)}")
        print()
        menu_choice: str = input("> ").lower()

        if menu_choice in ["n", "ng", "new game", "1"]:
            clearScreen()
            break
        elif menu_choice in ["htp", "?", "how", "2", "how to play"]:
            htp.Choice()
        elif menu_choice in ["credits", "c", "3"]:
            print(colored(f"{PROPERTY_PROJECT_NAME} by {PROPERTY_CREATOR}", BOLD))
            print(colored(f"Inspired by {PROPERTY_INSPIRATION}, Original Link: {PROPERTY_INSPIRATION_LINK}", BOLD))
            print(colored(f"Copyright {PROPERTY_COPYRIGHT}", BOLD))
            print()
            input("Press enter...")
        elif menu_choice in ["quit", "q", "4"]:
            print()
            print("Goodbye!")
            sleep(1)
            for goodbye in range(50):
                sleep(0.01)
                print(
                    "!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!")
            exit()
        else:
            print("Invalid choice.")
            sleep(1)

        clearScreen()


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------

# ! CLASSES
class GameState:
    def __init__(self) -> None:
        self.round_total: int = 0
        self.turn_total: int = 0
        self.goal: int = 21
        self.bet: int = 1
        self.saw: int = 8
        self.card_received: bool = False
        self.pass_counter: int = 0
        self.game_changed: bool = False
        self.glance_used: bool = False

        self.bot_consecutive_losses: int = 0
        self.bot_consecutive_wins: int = 0

        self.plyr_hit_count: int = 0
        self.plyr_pass_count: int = 0
        self.plyr_last_action: str = ""

        self.simulating: bool = False
        self.bot_sleep: bool = True


class Stats:
    def __init__(self) -> None:
        self.plyr_hits: int = 0
        self.plyr_pass: int = 0
        self.plyr_trumps_used: int = 0
        self.plyr_win_count: int = 0
        self.plyr_bust_count: int = 0
        self.bot_hits: int = 0
        self.bot_pass: int = 0
        self.bot_trumps_used: int = 0
        self.bot_win_count: int = 0
        self.bot_bust_count: int = 0


class Phase(Enum):
    ROUND_START = auto()
    PLYR_TURN = auto()
    BOT_TURN = auto()
    ROUND_END = auto()


class Player:
    def __init__(self, name: str, pos: int, cards: list[Card], trumps: list[Trump], active_trumps: list[Trump],
                 color: Color) -> None:
        self.name = name
        self.pos = pos
        self.cards = cards
        self.trumps = trumps
        self.active_trumps = active_trumps
        self.color = color


class Bot(Player):
    def __init__(self, name: str, pos: int, cards: list[Card], trumps: list[Trump], active_trumps: list[Trump],
                 color: Color, level: float, target_level: float, difficulty: int) -> None:
        super().__init__(name, pos, cards, trumps, active_trumps, color)
        self.level = level
        self.target_level = target_level
        self.difficulty = difficulty


class BotFeel:
    def __init__(self, name: str, can_trigger: bool, trigger: bool, ) -> None:
        self.name = name
        self.can_trigger = can_trigger
        self.trigger = trigger

    def activate(self, level_change: float, bot_ref: Bot, game_ref: Game) -> None:
        if not self.can_trigger:
            return
        self.trigger = True
        self.can_trigger = False
        bot_ref.target_level += level_change
        if game_ref.root and not game_ref.state.simulating:
            print(f"{self.name} Activated.")

    def reset(self) -> None:
        self.trigger = False
        self.can_trigger = True


class Card:
    def __init__(self, number: int, is_hidden: bool) -> None:
        self.number = number
        self.is_hidden = is_hidden


class Trump:
    def __init__(self, name: str, desc: str, active: bool, owner, effect, undo=None) -> None:
        self.name = name
        self.desc = desc
        self.active = active
        self.owner = owner
        self.effect = effect
        self.undo = undo

    def use(self, p):
        self.effect(p)

    def revert(self):
        if self.undo:
            self.undo()


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
def convertNames() -> list[str]:
    base = pathlib.Path(__file__).parent
    standard = base / "name_files" / "standard.txt"
    custom = base / "name_files" / "custom.txt"

    name_list: list[str] = []

    try:
        with open(standard, encoding="utf-8") as file:
            for raw_line in file:
                line = raw_line.strip()

                if not line:
                    continue

                name_list.append(line)

        with open(custom, encoding="utf-8") as file:
            for raw_line in file:
                line = raw_line.strip()

                if not line:
                    continue

                name_list.append(line)

        return name_list

    except FileNotFoundError:
        print("name_files/standard.txt or custom.txt not found. Using default names.")
        return ["Bot", "Opponent"]


name_list_bot: list[str] = convertNames()


# ---    --- --- ---

def getPlyrName() -> str:
    plyr_name: str = input("Player name: ")

    if not plyr_name:
        try:
            plyr_name = os.getlogin()
        except OSError:
            plyr_name = "Player"
        print(f"Set player name to {plyr_name}")
    elif len(plyr_name) > 20:
        plyr_name = plyr_name[:20]
        print(f"Player name too long, shortened to {plyr_name} (20chr limit).")

    return plyr_name


def getBotName() -> str:
    print("Note: Leave Opponent name empty to get a randomly selected one.")
    bot_name: str = input("Opponent name: ")

    if not bot_name:
        bot_name = r.choice(name_list_bot)
        print(f"Set opponent name to {bot_name} (randomly chosen from list)")
    elif len(bot_name) > 20:
        bot_name = bot_name[:20]
        print(f"Opponent name too long, shortened to {bot_name} (20chr limit).")

    return bot_name


# -----------------------------------------------------------------------------------------------------------------------

def getBotDifficulty() -> int:
    clearScreen()
    print(colored("Opponent Difficulty:", BOLD))
    print()
    print(colored(" VERSION 1", UNDERLINE))
    print("     - Stupid\n"
          "     - No emotions\n"
          "     - No Trump Usage\n")
    print(colored(" VERSION 2", UNDERLINE))
    print("     - Slightly smarter\n"
          "     - Emotions\n"
          "     - Basic Trump usage\n")
    print(colored(" VERSION 3", UNDERLINE))
    print("     - Smart\n"
          "     - Emotions\n"
          "     - Advanced Trump usage\n")
    print(colored(" VERSION 4", UNDERLINE))
    print("     - Smart + Future Proofing\n"
          "     - Emotions\n"
          "     - Advanced Trump usage\n")
    print()
    print(colored(" VERSION 5", UNDERLINE))
    print("     - Smart + Future Proofing\n"
          "     - Emotions\n"
          "     - Combo Trump usage\n")
    print()

    while True:
        choice = input("Choose your opponent (number): ")

        if not choice:
            print("No input detected, automatically chosen VERSION 5.")
            sleep(1)
            clearScreen()
            return 5
        elif not choice.isdigit():
            print("Invalid choice.")
        else:
            choice = int(choice)
            if choice not in [1, 2, 3, 4, 5]:
                print("Invalid choice.")
            else:
                print(f"Chosen opponent VERSION {choice}")
                sleep(1)
                clearScreen()
                return choice


# -----------------------------------------------------------------------------------------------------------------------

# ? PLAYER SETUP
# pick color
def PickColor(name: str) -> Color:
    print()
    for index, color in enumerate(custom_colors):
        sleep(0.01)
        print(f"{index + 1}. {color.name}: {colored(name, color)}")

    while True:
        choice: str = input("Choose a color (number): ")
        random_choice = r.choice(custom_colors)
        if not choice or not choice.isdigit():
            print(f"Not a number. Randomly selected {colored(random_choice.name, random_choice)}")
            sleep(1)
            clearScreen()
            return random_choice

        index = int(choice) - 1
        if index < 0 or index >= len(custom_colors):
            print(f"None selected. Randomly selected {colored(random_choice.name, random_choice)}.")
            sleep(1)
            clearScreen()
            return random_choice

        color_picked = custom_colors[index]
        print(f"Picked {colored(color_picked.name, color_picked)}")
        sleep(1)

        clearScreen()
        return color_picked


# players setup
def setup_players() -> tuple[Player, Bot]:
    bot_difficulty = getBotDifficulty()
    plyrName = getPlyrName()
    botName = getBotName()
    plyrColor = PickColor(plyrName)
    botColor = r.choice(custom_colors)
    plyr_setup = Player(name=plyrName, pos=0, cards=[], trumps=[], active_trumps=[], color=plyrColor)
    bot_setup = Bot(name=botName, pos=16, cards=[], trumps=[], active_trumps=[], color=botColor, level=1.0,
                    target_level=1.0, difficulty=bot_difficulty)
    return plyr_setup, bot_setup


# ?CLASS VARS

# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------


# ?cards

def create_deck():
    return [Card(i, False) for i in range(1, 12)]


# ?trumps
# add number trumps
trump_2card: Trump = Trump(name="🃂 2-Card", desc="Gives you a 2-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 2, False))
trump_3card: Trump = Trump(name="🃃 3-Card", desc="Gives you a 3-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 3, False))
trump_4card: Trump = Trump(name="🃄 4-Card", desc="Gives you a 4-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 4, False))
trump_5card: Trump = Trump(name="🃅 5-Card", desc="Gives you a 5-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 5, False))
trump_6card: Trump = Trump(name="🃆 6-Card", desc="Gives you a 6-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 6, False))
trump_7card: Trump = Trump(name="🃇 7-Card", desc="Gives you a 7-Card if it's available.", active=False, owner=None,
                           effect=lambda p: trumpReceiveX_Card(p, 7, False))
# go for trumps
trump_go_for_17: Trump = Trump(name="🃣 Go for 17", desc="Changes the goal to 17.", active=True, owner=None,
                               effect=lambda p: trumpGoFor(17), undo=lambda: trumpGoForRevert())
trump_go_for_24: Trump = Trump(name="🃤 Go for 24", desc="Changes the goal to 24.", active=True, owner=None,
                               effect=lambda p: trumpGoFor(24), undo=lambda: trumpGoForRevert())
trump_go_for_27: Trump = Trump(name="🃥 Go for 27", desc="Changes the goal to 27.", active=True, owner=None,
                               effect=lambda p: trumpGoFor(27), undo=lambda: trumpGoForRevert())
# bet trumps
trump_1up: Trump = Trump(name="🃦 Once-Up", desc="Raises the bet by 1.", active=True, owner=None,
                         effect=lambda p: trumpBet(1), undo=lambda: trumpBet(-1))
trump_2up: Trump = Trump(name="🃧 Twice-Up", desc="Raises the bet by 2.", active=True, owner=None,
                         effect=lambda p: trumpBet(2), undo=lambda: trumpBet(-2))
trump_shield: Trump = Trump(name="🃨 Shield", desc="Lowers the bet by 1.", active=True, owner=None,
                            effect=lambda p: trumpBet(-1), undo=lambda: trumpBet(1))
trump_shield_plus: Trump = Trump(name="🃩 Shield+", desc="Lowers the bet by 2.", active=True, owner=None,
                                 effect=lambda p: trumpBet(-2), undo=lambda: trumpBet(2))
trump_bless: Trump = Trump(name="🂿 Bless",
                           desc="Allows you to survive even if you lose the round in the following turn.", active=True,
                           owner=None, effect=lambda p: trumpBlessUse())
trump_bloodshed: Trump = Trump(name="🃠 Bloodshed",
                               desc="Allows you to destroy the most recently placed trump card and raise the bet by 1.",
                               active=True, owner=None, effect=lambda p: trumpBloodshed(), undo=lambda: trumpBet(-1))
trump_destroy: Trump = Trump(name="🃡 Destroy", desc="Allows you to destroy the most recently placed trump card.",
                             active=False, owner=None, effect=lambda p: trumpDestroyLast())
trump_reincarnation: Trump = Trump(name="🃢 Reincarnation",
                                   desc="Allows you to destroy the most recently placed trump card and draw a trump card.",
                                   active=False, owner=None, effect=lambda p: trumpReincarnation(p))
# deck trumps
trump_hush: Trump = Trump(name="🃲 Hush", desc="Allows you to draw a hidden card.", active=False, owner=None,
                          effect=lambda p: cardGive(p, 1, True, True, False))
trump_perfect_draw: Trump = Trump(name="🃯 Perfect Draw",
                                  desc="Allows you to draw the exact card necessary to reach the goal if available.",
                                  active=False, owner=None, effect=lambda p: trumpPerfDraw(p))
trump_refresh: Trump = Trump(name="🃴 Refresh", desc="Clear your deck and draw 2 new cards.", active=False, owner=None,
                             effect=lambda p: trumpClear(p))
trump_remove: Trump = Trump(name="🃱 Remove", desc="Remove the last card from your opponents deck.", active=False,
                            owner=None, effect=lambda p: trumpReturn(p, True))
trump_return: Trump = Trump(name="🃳 Return", desc="Return the last card you drew from your deck.", active=False,
                            owner=None, effect=lambda p: trumpReturn(p, False))
trump_exchange: Trump = Trump(name="🃪 Exchange", desc="Allows you to swap your most recent card with your opponents.",
                              active=False, owner=None, effect=lambda p: trumpSwap())
trump_disservice: Trump = Trump(name="🃰 Disservice", desc="Force your opponent to draw a card.", active=False,
                                owner=None, effect=lambda p: trumpDisservice(p))
trump_friendship: Trump = Trump(name="🃵 Friendship", desc="Makes you and your opponent draw 2 trump cards.",
                                active=False, owner=None, effect=lambda p: trumpFriendship(p))

# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------

# ?DIALOGUE VARS
# player dialogue
hit_dialogue: list[str] = ["Hit.", "Give me a card.", "A card.", "A card, please.", "One more.", "Give me another."]

pass_dialogue: list[str] = ["Pass.", "No need.", "No, thanks.", "I'm done.", "I'm passing.", "I don't want one.",
                            "I'm finished.", "I'll pass.", "No thank you."]

# bot dialogue
hit_dialogue_by_emotion: dict[str, list[str]] = {"Overconfident": ["Definitely.", "Obviously.", "Another one."],
                                                 "Confident": ["Hit.", "Give me a card.", "One more."],
                                                 "Neutral": ["A card.", "A card, please.", "Give me another."],
                                                 "Anxious": ["I... hit.", "Fine, one more.", "Just one."],
                                                 "Desperate": ["I have to.", "No choice.", "Give me something."]}

pass_dialogue_by_emotion: dict[str, list[str]] = {"Overconfident": ["I'm done.", "Don't need more.", "That's enough."],
                                                  "Confident": ["Pass.", "No need.", "I'm finished."],
                                                  "Neutral": ["I'll pass.", "No thank you.", "I'm passing."],
                                                  "Anxious": ["I... pass.", "No more.", "That's enough for me."],
                                                  "Desperate": ["Can't anymore.", "I give up hitting.",
                                                                "That's all I've got."]}

# glance
glance_result_fail: list[str] = ["Nothing seems different.", "You don't think anything changed.", "Nothing seems off.",
                                 "Everything seems fine.", "You can't read them.", "They give nothing away.",
                                 "Nothing catches your eye.", "Hard to tell.", ]

glance_result_used: list[str] = ["Best not to look again.", "You feel your opponent getting suspicious of you.",
                                 "Best to focus on your cards.", "Don't waste your time.", "You already checked.",
                                 "You're starting to stare.", "They've noticed you watching.",
                                 "Focus on your own hand.", ]


def getGlance(player: Player) -> str:
    emotion: str = botSetEmotion()
    name: str = colored(player.name, player.color)
    poss: str = make_possessive(player.name)
    poss_name: str = colored(poss, player.color)

    glance_result_by_emotion: dict[str, list[str]] = {
        "Overconfident": [f"{name} is smirking at you.", f"{name} has a menacing glint in their eyes.",
                          f"{name} looks almost bored.", f"{name} leans back, entirely at ease.",
                          f"{name} seems to be enjoying themselves a little too much.",
                          f"{name} catches your eye and holds it, unbothered.",
                          f"{name} is barely paying attention to their cards.", f"You catch {name} suppressing a grin.",
                          f"{name} taps the table once, like they're waiting for you to give up.",
                          f"{name} looks at you like the outcome is already decided.", ],
        "Confident": [f"{name} is smiling.", f"{name} looks comfortable.", f"{name} seems relaxed, not rushed.",
                      f"{name} gives a small, quiet nod to themselves.",
                      f"{name} looks like they know something you don't.", f"{name} appears steady, unhurried.",
                      f"There's a calm certainty in {poss_name} expression.",
                      f"{name} glances at their cards and looks satisfied.",
                      f"{name} doesn't seem worried in the slightest.", ],
        "Neutral": [f"{name} is looking at their cards intently.", f"{name} is focused, unreadable.",
                    f"{name} shows no reaction.", f"{name} is giving nothing away.", f"{name} looks calm, measured.",
                    f"You can't tell what {name} is thinking.", f"{name} taps a finger slowly on the table.",
                    f"{name} pauses, considering.", f"{name} glances between their cards and the board.",
                    f"{name} seems composed.", ],
        "Anxious": [f"You see a bead of sweat roll down {poss_name} forehead.", f"{name} keeps glancing at the saw.",
                    f"{name} is fidgeting slightly.", f"{name} is chewing the inside of their cheek.",
                    f"There's a tension in {poss_name} jaw.",
                    f"{name} exhales slowly, like they're trying to steady themselves.",
                    f"{name} taps their fingers in an uneven rhythm.", f"You catch {name} blinking too quickly.",
                    f"{name} looks like they're running numbers in their head.", f"{name} shifts in their seat.",
                    f"Something about {poss_name} posture looks stiff.", ],
        "Desperate": [f"{name} is sweating profusely.", f"{name} looks pale.",
                      f"{name} is gripping their cards too tightly.",
                      f"You can see {poss_name} hands trembling slightly.", f"{name} is staring at the saw.",
                      f"{name} mutters something under their breath.", f"{name} won't meet your eyes.",
                      f"There's a visible tension across {poss_name} shoulders.", f"{name} swallows hard.",
                      f"{name} looks like they're barely holding it together.",
                      f"The colour has drained from {poss_name} face.",
                      f"{name} keeps looking at their cards like something might change.", ], }

    emotion_list: list[str] = glance_result_by_emotion[emotion]
    line_choice: str = r.choice(emotion_list)

    return line_choice


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------

class Game:
    def __init__(self, player: Player, non_player: Bot) -> None:
        self.plyr = player
        self.bot = non_player
        self.state = GameState()
        self.stats = Stats()
        self.all_cards: list[Card] = create_deck()
        self.available_cards: list[Card] = list(self.all_cards)
        self.all_trumps: list[Trump] = [trump_2card, trump_3card, trump_4card, trump_5card, trump_6card, trump_7card,
                                        trump_go_for_17, trump_go_for_24, trump_go_for_27, trump_1up, trump_2up,
                                        trump_shield, trump_shield_plus, trump_bless, trump_bloodshed, trump_destroy,
                                        trump_reincarnation, trump_hush, trump_perfect_draw, trump_refresh,
                                        trump_remove, trump_return, trump_exchange, trump_disservice, trump_friendship]
        self.active_trumps: list[Trump] = []
        self.phase = Phase.ROUND_START
        self.root: bool = False

        # ? BOT FEELS
        self.feel_lost_lead = BotFeel(name="LostLead", can_trigger=True, trigger=False)
        self.feel_gain_lead = BotFeel(name="GainLead", can_trigger=True, trigger=False)
        self.feel_bust_risk = BotFeel(name="BustRisk", can_trigger=True, trigger=False)
        self.feel_winning = BotFeel(name="Winning", can_trigger=True, trigger=False)
        self.feel_low_cards = BotFeel(name="LowCardsLeft", can_trigger=True, trigger=False)
        self.feel_hit_goal = BotFeel(name="HitGoal", can_trigger=True, trigger=False)
        self.feel_saw_danger = BotFeel(name="SawDanger", can_trigger=True, trigger=False)
        self.feel_saw_near_plyr = BotFeel(name="SawNearPlyr", can_trigger=True, trigger=False)
        self.feel_high_bet = BotFeel(name="HighBet", can_trigger=True, trigger=False)

        self.feels: list[BotFeel] = [self.feel_lost_lead, self.feel_gain_lead, self.feel_winning, self.feel_high_bet,
                                     self.feel_hit_goal, self.feel_low_cards, self.feel_saw_danger, self.feel_bust_risk,
                                     self.feel_saw_near_plyr]

    def snapshot(self) -> dict[str, Any]:
        return {  # Card totals
            "pt": cardTotal(plyr)["total"], "bt": cardTotal(bot)["total"], "pv": cardTotal(plyr)["visible"],
            "bv": cardTotal(bot)["visible"],

            # Card counts (not the actual cards to avoid ref issues)
            "plyr_card_count": len(plyr.cards), "bot_card_count": len(bot.cards),
            "deck_size": len(self.available_cards),

            # Collections: shallow copies sufficient for read-only, use deep_snapshot() for sim
            "available_cards": list(self.available_cards), "active_trumps": list(self.active_trumps),
            "active_trump_names": [trumpBaseName(t) for t in self.active_trumps],  # safe, no refs
            "active_trump_owners": [t.owner is bot for t in self.active_trumps],  # safe

            # Trump counts
            "plyr_trump_count": len(plyr.trumps), "bot_trump_count": len(bot.trumps),

            # State
            "bet": self.state.bet, "goal": self.state.goal, "saw": self.state.saw,
            "pass_counter": self.state.pass_counter, "round_total": self.state.round_total,
            "turn_total": self.state.turn_total,

            # Positional
            "plyr_pos": plyr.pos, "bot_pos": bot.pos, "saw_dist_bot": abs(self.state.saw - bot.pos),
            "saw_dist_plyr": abs(self.state.saw - plyr.pos),

            # Player behavior
            "plyr_last_action": self.state.plyr_last_action, "plyr_hit_count": self.state.plyr_hit_count,

            # Bot emotion
            "bot_level": bot.level, "bot_target_level": bot.target_level, "bot_emotion": botSetEmotion(), }

    def deep_snapshot(self) -> dict[str, Any]:
        """
        Full deep copy of all mutable game state.
        Use this before simulating trump effects; restore with restore_snapshot().
        """
        return {"available_cards": deepcopy(self.available_cards), "active_trumps": deepcopy(self.active_trumps),
                "plyr_active_trumps": deepcopy(plyr.active_trumps), "bot_active_trumps": deepcopy(bot.active_trumps),
                "plyr_cards": deepcopy(plyr.cards), "bot_cards": deepcopy(bot.cards),
                "plyr_trumps": deepcopy(plyr.trumps), "bot_trumps": deepcopy(bot.trumps), "goal": self.state.goal,
                "bet": self.state.bet, "saw": self.state.saw, "pass_counter": self.state.pass_counter,
                "bot_level": bot.level, "bot_target_level": bot.target_level, }

    def restore_snapshot(self, snap: dict) -> None:
        """
        Restores all mutable state from a deep_snapshot().
        Does NOT restore dialogue, stats, or turn counters.
        """
        self.available_cards = snap["available_cards"]
        self.active_trumps = snap["active_trumps"]
        plyr.active_trumps = snap["plyr_active_trumps"]
        bot.active_trumps = snap["bot_active_trumps"]
        plyr.cards = snap["plyr_cards"]
        bot.cards = snap["bot_cards"]
        plyr.trumps = snap["plyr_trumps"]
        bot.trumps = snap["bot_trumps"]
        self.state.goal = snap["goal"]
        self.state.bet = snap["bet"]
        self.state.saw = snap["saw"]
        self.state.pass_counter = snap["pass_counter"]
        bot.level = snap["bot_level"]
        bot.target_level = snap["bot_target_level"]


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------

# !FUNCTIONS

# -----------------------------------------------------------------------------------------------------------------------
# ? other FUNCS
def make_possessive(name: str) -> str:
    if not name:
        return name

    if name[-1] == "s":
        return name + "'"
    else:
        return name + "'s"


# ? trump FUNCS
# func to get trump cards
def trumpChance(player: Player) -> None:
    trump_chance: float = r.random()
    if trump_chance <= 0.33:
        trumpGive(player, 1)


# func to give a trump to a player
def trumpGive(player: Player, amount: int) -> None:
    for i in range(amount):
        temp_trump: Trump = deepcopy(r.choice(game.all_trumps))
        player.trumps.append(temp_trump)
        if not game.state.simulating:
            if player == plyr:
                print(f"◆ {colored(plyr.trumps[-1].name, UNDERLINE)} trump card drawn.")
            elif player == bot:
                print(f"◇ {colored(bot.name, bot.color)} has drawn a trump card.")
        temp_trump.owner = player


# ---    --- --- ---

# func to show ONLY plyr's trump cards
def trumpShowPlyr() -> None:
    if not plyr.trumps:  # if there are no trumps
        print(colored("✗ No available trumps.", B_BLACK))
    else:  # if there are trumps
        for index, trump in enumerate(plyr.trumps):  # loops with the index and value of the list
            print(f"{index + 1}. ◆ {trump.name}: {trump.desc}")  # prints the index of the list, then the name and
            # description of the trumps
            sleep(0.25)
    print("")


# ---    --- --- ---

# func for Go For Trump
def trumpGoFor(trump_number: int) -> None:
    game.state.goal = trump_number
    if not game.state.simulating:
        print(f"Goal set to {colored(str(game.state.goal), UNDERLINE + CYAN)}")


# func to revert Go For
def trumpGoForRevert() -> None:
    # find the most recent remaining go-for trump, or restore default
    remaining_go_fors = [t for t in game.active_trumps if trumpBaseName(t) in _GO_FOR_NAMES]

    if remaining_go_fors:
        last = remaining_go_fors[-1]
        game.state.goal = int(trumpBaseName(last).split()[-1])
    else:
        game.state.goal = 21


# func for raising/lowering bet
def trumpBet(trump_number: int) -> None:
    game.state.bet += trump_number
    if game.state.bet <= 0:
        game.state.bet = 0
    if not game.state.simulating:
        print(f"Bet set to {colored(str(game.state.bet), YELLOW)}")


# ---    --- --- ---

# func for Receive x-Card Trump
def trumpReceiveX_Card(player: Player, card: int, is_hidden: bool) -> None:
    card_exists: bool = False
    for i in game.available_cards:
        if card == i.number:  # if there are cards left
            temp_index: int = game.available_cards.index(i)  # obtains the index value of the needed card
            temp_card: Card = game.available_cards[temp_index]  # gets the card from the index
            game.available_cards.remove(temp_card)  # removes taken card from the available card list
            player.cards.append(temp_card)  # adds the card to the given list
            if not game.state.simulating:
                print(f"{player.name} received 🂡 {temp_card.number}")
            if is_hidden:
                temp_card.is_hidden = True
            game.state.card_received = True
            card_exists = True
            break
    if not card_exists:  # if there are no more cards left
        if not game.state.simulating:
            print(colored("✗ This card is not available.", B_BLACK))
        game.state.card_received = False


# func for Perfect Draw
def trumpPerfDraw(player: Player) -> None:
    temp_total: int = cardTotal(player)["total"]
    temp_number: int = game.state.goal - temp_total  # the number required for the perfect draw
    temp_received: bool = False
    for class_value in game.available_cards:
        if class_value.number == temp_number:
            temp_perf_draw: Card = class_value
            trumpReceiveX_Card(player, temp_perf_draw.number, False)
            temp_received = True
            break
    if not temp_received:  # if card is not available
        if not game.state.simulating:
            print(f"{colored("✗ This card is not available.", B_BLACK)}")


# ---    --- --- ---

# func for clearing deck
def trumpClear(player: Player) -> None:
    game.available_cards.extend(player.cards)  # adds all players cards to available cards
    for cards in game.available_cards:
        cards.is_hidden = False  # sets all cards to unhidden in case they were
    player.cards.clear()  # clears player cards
    cardGive(player, 2, True, False, False)  # gives two cards
    if player.cards:
        player.cards[0].is_hidden = True


# ---    --- --- ---

# func for friendship
def trumpFriendship(player: Player) -> None:
    player2 = getOpponent(player)

    trumpGive(player, 2)
    trumpGive(player2, 2)


# ---    --- --- ---

# func for swapping cards
def trumpSwap() -> None:
    if not plyr.cards or not bot.cards:
        return
    pc = plyr.cards[-1]
    bc = bot.cards[-1]
    plyr.cards[-1] = bc
    bot.cards[-1] = pc
    if not game.state.simulating:
        print(f"{colored(plyr.name, plyr.color)} received {bc.number}.")
        print(f"{colored(bot.name, bot.color)} received {pc.number}.")


# ---    --- --- ---


def trumpDisservice(player: Player) -> None:
    player2: Player = getOpponent(player)
    if game.available_cards:  # if there are cards left
        temp_card: Card = r.choice(game.available_cards)  # takes a random card from available cards
        game.available_cards.remove(temp_card)  # removes taken card from the available card list
        player2.cards.append(temp_card)  # adds the card to the given list
        if not game.state.simulating:
            print(f"{colored(player2.name, player2.color)} received 🂡 {player2.cards[-1].number}.")
    else:  # if there are no more cards left
        if not game.state.simulating:
            print(f"{colored("✗ No cards available.", B_BLACK)}")
        return


# ---    --- --- ---

# func for returning cards
def trumpReturn(player: Player, swap: bool) -> None:
    target = getOpponent(player)

    if target.cards and swap:
        if not game.state.simulating:
            print(colored(str(target.cards[-1].number), STRIKETHROUGH + B_BLACK))
        game.available_cards.append(target.cards.pop())
        game.available_cards[-1].is_hidden = False
    elif player.cards and not swap:
        if not game.state.simulating:
            print(colored(str(player.cards[-1].number), STRIKETHROUGH + B_BLACK))
        game.available_cards.append(player.cards.pop())
        game.available_cards[-1].is_hidden = False


# ---    --- --- ---

def trumpBlessUse() -> None:
    if not game.state.simulating:
        print("Bless activated.")


# func for surviving last round
def trumpBlessActivate(loser: Player, bless_trump: Trump) -> None:
    print(f"{colored(loser.name, loser.color)} is protected by Bless.")
    game.active_trumps.remove(bless_trump)
    loser.active_trumps.remove(bless_trump)
    bless_trump.owner = None


# ---    --- --- ---

# func for deleting the last active trump
def trumpDestroyLast() -> None:
    if not game.active_trumps:
        return
    last_trump = game.active_trumps.pop()
    owner = last_trump.owner
    if not game.state.simulating:
        print(
            f"{colored(last_trump.name, STRIKETHROUGH)} (from {colored(make_possessive(owner.name), owner.color)} deck)")
    # most recent trump has been destroyed
    if last_trump in owner.active_trumps:
        owner.active_trumps.remove(last_trump)
    last_trump.revert()  # reverts the effect of the trump card


# ---    --- --- ---

# func for bloodshed
def trumpBloodshed() -> None:
    trumpDestroyLast()  # calls trump destroy last to remove the last active trump
    trumpBet(1)  # raises the bet by 1


# func for reincarnation
def trumpReincarnation(player: Player) -> None:
    trumpDestroyLast()  # calls trump destroy last to remove the last active trump
    trumpGive(player, 1)  # gives a trump to the player


# ---    --- --- ---

# func for showing all active trumps
def activeTrumpInfo() -> None:
    if not game.active_trumps:
        return

    print(f"All active trumps:")
    for i in game.active_trumps:
        print(f"{i.name}", end=" | ")
    print()
    print(f"{colored(plyr.name, plyr.color)}'s active trumps:")
    for i in plyr.active_trumps:
        print(f"{i.name}", end=" | ")
    print()
    print(f"{colored(bot.name, bot.color)}'s active trumps:")
    for i in bot.active_trumps:
        print(f"{i.name}", end=" | ")
    print()


# -----------------------------------------------------------------------------------------------------------------------

# ?card FUNCS
# func to give cards
def cardGive(player: Player, amount: int, should_print: bool, is_hidden: bool, ignore_overload: bool) -> None:
    card_overload: bool = cardTotal(player)["total"] >= game.state.goal
    if not card_overload or ignore_overload:
        for i in range(amount):  # gives as many cards as was asked
            if game.available_cards:  # if there are cards left
                temp_card: Card = r.choice(game.available_cards)  # takes a random card from available cards
                game.available_cards.remove(temp_card)  # removes taken card from the available card list

                if is_hidden:
                    temp_card.is_hidden = True

                player.cards.append(temp_card)  # adds the card to the given list
                game.state.card_received = True

                if should_print and not is_hidden and not game.state.simulating:
                    print(f"{colored(player.name, player.color)} received 🂡 {player.cards[-1].number}.")
                elif should_print and is_hidden and not game.state.simulating:
                    print(f"{colored(player.name, player.color)} received 🂠 ▓▓▓.")
            else:  # if there are no more cards left
                if not game.state.simulating:
                    print(f"{colored("✗ No cards available.", B_BLACK)}")
                game.state.card_received = False
    else:
        if player == plyr:
            if not game.state.simulating:
                print(colored("✗ You have too many cards!", B_BLACK))
            game.state.card_received = False
        else:
            if not game.state.simulating:
                print(f"{colored(bot.name, bot.color)} has not received a card.")
            game.state.card_received = False


# func to count the total cards of a player
def cardTotal(player: Player) -> dict[str, int]:
    temp_count: int = 0
    true_count: int = 0
    visible_aces: int = 0
    total_aces: int = 0

    for i in player.cards:
        true_count += i.number  # ignores if statements, aka true number including hidden cards
        if i.number == 11:
            total_aces += 1
        if not i.is_hidden:  # if the card isn't hidden it gets added to the total count
            temp_count += i.number
            if i.number == 11:
                visible_aces += 1

    # flip visible 11s to 1s if busting (subtract 10 per ace)
    while temp_count > game.state.goal and visible_aces > 0:
        temp_count -= 10
        visible_aces -= 1

    # same for true count
    while true_count > game.state.goal and total_aces > 0:
        true_count -= 10
        total_aces -= 1

    return {"visible": temp_count, "total": true_count}


# func for printing out all cards in the players and the bots decks
def cardsPrint() -> None:
    print(f"{colored(make_possessive(plyr.name), plyr.color)} Cards:")
    for i in plyr.cards:
        if i.is_hidden:
            print(f"🂠 {colored(f"({i.number})", REVERSE)}")
        else:
            print(f"🂡 {colored(str(i.number), REVERSE)}")
    print(f"Total: vis - {str(cardTotal(plyr)["visible"])}, all - {colored(str(cardTotal(plyr)["total"]), UNDERLINE)}")
    # calls cardCount function with the player's cards
    print()

    print(f"{colored(make_possessive(bot.name), bot.color)} Cards:")
    for i in bot.cards:
        if i.is_hidden:
            if not game.root:  # if the player isn't root then the cards stay hidden
                print("🂠 ▓▓▓")
            else:
                print(f"🂠 {i.number}")
        else:
            print(f"🂡 {i.number}")
    if not game.root:
        print(f"Total: ??? + {str(cardTotal(bot)["visible"])}")  # calls cardCount function with the bot's cards
    else:
        print(f"Total: {str(cardTotal(bot)["total"])} (including Hidden)")

    has_ace = any(c.number == 11 for c in plyr.cards + bot.cards)
    if has_ace:
        print("(11 acts as 1 if total exceeds goal)")


# -----------------------------------------------------------------------------------------------------------------------

# ?round FUNCS

# func for round start ie two cards get + 1 hidden
def roundStart() -> None:
    game.state.round_total += 1  # increments the round amount by one
    game.state.turn_total = 1
    game.state.bet = game.state.round_total  # increments bet with the roundTotal
    game.state.goal = 21  # resets goal to 21

    start_trump: int = game.state.round_total - 1 if game.state.round_total <= 3 else 2

    print(f"{colored(f"Round: {game.state.round_total}", UNDERLINE + BOLD)}")

    cardGive(plyr, 2, False, False, False)  # gives two cards to players
    cardGive(bot, 2, False, False, False)
    trumpGive(plyr, start_trump)
    trumpGive(bot, start_trump)

    bot.cards[0].is_hidden = True  # sets the bots first card to hidden
    plyr.cards[0].is_hidden = True
    # prints cards
    cardsPrint()  # calls cardsPrint to print all given cards
    print()
    print(
        f"Goal: {colored(str(game.state.goal), CYAN + UNDERLINE)} - Bet: {colored(str(game.state.bet), YELLOW)}")  # prints the current goal and the bet amount
    print(f"Saw Position: {colored(str(game.state.saw), RED)}")
    print()


# ---    --- --- ---

# func for hit ie receiving a card to end turn
def hitTurn(player: Player) -> None:
    if player is bot:
        emotion = botSetEmotion()
        dialogue = r.choice(hit_dialogue_by_emotion.get(emotion, hit_dialogue))
        game.stats.bot_hits += 1
    else:
        dialogue = r.choice(hit_dialogue)
        game.state.plyr_hit_count += 1
        game.state.plyr_last_action = "hit"
        game.stats.plyr_hits += 1
    print(f"{colored(player.name, player.color)}: '{dialogue}'")
    cardGive(player, 1, True, False, False)  # calls to give a card to the given plyr
    if game.state.card_received:  # if a card was actually given
        trumpChance(player)
    registerGameChange()


# func to pass current turn
def passTurn(player: Player) -> None:
    if player is bot:
        emotion = botSetEmotion()
        dialogue = r.choice(pass_dialogue_by_emotion.get(emotion, pass_dialogue))
        game.stats.bot_pass += 1
    else:
        dialogue = r.choice(pass_dialogue)
        game.state.plyr_pass_count += 1
        game.state.plyr_last_action = "pass"
        game.stats.plyr_pass += 1
    print(f"{colored(player.name, player.color)}: '{dialogue}'")
    registerPass()


# ---    --- --- ---

def checkRoundEnd() -> bool:
    return game.state.pass_counter >= 2


def registerGameChange() -> None:
    if game.state.pass_counter > 0:
        game.state.pass_counter = 0
    game.state.game_changed = True  # this applies whenever a trump or hit is used, applies for the rest of the round


def registerPass() -> None:
    if not game.state.game_changed:  # game is not changed if a player doesn't use a trump or doesn't hit
        game.state.pass_counter += 1


# ---    --- --- ---

# func to get round info
def infoTurn() -> None:
    clearScreen()
    print(colored(f"Round: {game.state.round_total}", BOLD + UNDERLINE))
    print(colored(f"Turn: {game.state.turn_total}", UNDERLINE))
    cardsPrint()  # calls cardsPrint to print all given cards
    print()
    activeTrumpInfo()
    print()
    print(f"Goal: {colored(str(game.state.goal), CYAN + UNDERLINE)} - Bet: {colored(str(game.state.bet), YELLOW)}")
    # prints the current goal and the bet amount
    print(f"Saw Position: {colored(str(game.state.saw), RED)}")
    print()
    if game.root:
        print("ROOT STUFF")
        print(f"{make_possessive(bot.name)} Trumps:")
        for trump in bot.trumps:
            print(trump.name, end=" | ")
        print()
        print("Available Cards:")
        for card in game.available_cards:
            print(card.number, end=" | ")
        print()


# ---    --- --- ---

# ?CHOOSE TRUMP FUNCS
# func to choose trump
def chooseTrump(player: Player) -> None:
    if player == plyr:
        trumpShowPlyr()
    if not player.trumps:
        return

    choice: str = input("Choose a trump (number): ")

    if not choice.isdigit():
        print("Not a number.")
        return

    index = int(choice) - 1
    if index < 0 or index >= len(player.trumps):
        print("None selected.")
        return

    selected = player.trumps[index]
    useTrump(selected, player)


# func to use the selected trump
def useTrump(trump: Trump, player: Player) -> None:
    if player is plyr:
        print(f"{colored(trump.name, UNDERLINE)} selected.")
        game.stats.plyr_trumps_used += 1
    else:
        game.stats.bot_trumps_used += 1

    trump.use(player)
    player.trumps.remove(trump)
    if trump.active:
        trump.owner = player
        player.active_trumps.append(trump)
        game.active_trumps.append(trump)
    else:
        trump.owner = None
    registerGameChange()


# ---    --- --- ---
def useGlance(already_used: bool) -> None:
    glance_chance: float = r.random()
    emotion: str = botSetEmotion()

    readability: dict[str, float] = {"Overconfident": 0.95, "Confident": 0.75, "Neutral": 0.40, "Anxious": 0.80,
                                     "Desperate": 0.95, }

    if already_used:
        already_used_line: str = r.choice(glance_result_used)
        print(colored(f"✗ {already_used_line}", B_BLACK))
        return
    else:
        if glance_chance <= readability.get(emotion, 0.5):
            print(getGlance(bot))
        else:
            fail_line: str = r.choice(glance_result_fail)
            print(f"✗ {fail_line}")

    game.state.glance_used = True


# ---    --- --- ---

# func to get the choice for the current turn as player
def plyrTurn() -> None:
    game.state.game_changed = False
    game.state.glance_used = False

    while True:
        print()
        print("① Hit, ② Pass, ③ Info, ④ Trumps, ⑤ Glance, ⑥ HTP, ⑦ Extra Commands")
        choice: str = input("> ")

        choice = choice.strip().lower()
        if not choice:
            continue

        if choice in ["1", "hit", "h"]:
            hitTurn(plyr)
            break

        elif choice in ["2", "pass", "p"]:
            passTurn(plyr)
            break

        elif choice in ["3", "info", "i"]:
            infoTurn()

        elif choice in ["4", "trump", "trumps", "t"]:
            chooseTrump(plyr)

        elif choice in ["5", "glance", "g"]:
            useGlance(game.state.glance_used)

        elif choice in ["6", "htp", "how to play", "?", "help"]:
            htp.Choice()

        elif choice in ["7", "extra", "commands", "e", "extra commands"]:
            plyrShowExtraCommands()

        else:
            plyrExtraCommands(choice)

    game.state.turn_total += 1


def plyrShowExtraCommands():
    print("Snap - (ROOT): Gives you all current game information")
    print("Bot Sleep: Disables the waiting time in the bot's turn")
    print("Give Card {number} {player} - (ROOT): Gives you the card if available.")
    print("Give Trump {trump} {player} {amount} - (ROOT): Gives you the chosen trump amount of times.")
    print("Add Name {name}: Appends a name to the pool of names for the Opponent.")
    print("Note: {player} has to be 'plyr' or 'bot'")


def plyrExtraCommands(choice: str) -> None:
    split_choice: list[str] = choice.split(" ")

    if choice == "snap" and game.root:
        pprint(game.snapshot())
    elif choice == "snap" and not game.root:
        print("You don't have ROOT permissions.")

    elif choice == "bot sleep":
        botSleepToggle()

    elif split_choice[0] == "give" and game.root:
        rootGiveTry(split_choice)
    elif split_choice[0] == "give" and not game.root:
        print("You don't have ROOT permissions.")

    elif split_choice[0] == "add" and split_choice[1] == "name":
        try:
            addNameCustom(split_choice)
        except IndexError:
            print("Invalid input.")

    else:
        print("Invalid input.")


def botSleepToggle() -> None:
    if game.state.bot_sleep:
        game.state.bot_sleep = False
        print("Bot Sleep Disabled")
    else:
        game.state.bot_sleep = True
        print("Bot Sleep Enabled")


def addNameCustom(split_choice: list[str]) -> None:
    name: str = "".join(split_choice[2:])
    if not name:
        print("No name provided.")
        return
    base = pathlib.Path(__file__).parent
    filename = base / "name_files" / "custom.txt"

    with open(filename, encoding="utf-8", mode="a") as file:
        file.write(name + "\n")
        print(f"Added '{name}' to custom.txt.")


def rootGiveTry(split_choice: list[str]) -> None:
    try:
        if split_choice[3] == "plyr":
            rootGive(split_choice, plyr)
        elif split_choice[3] == "bot":
            rootGive(split_choice, bot)
    except IndexError:
        print("Invalid input.")


def rootGive(choice: list[str], player: Player) -> None:
    if len(choice) == 4:
        if choice[1] == "card":
            rootGiveCard(choice, player)
    elif len(choice) == 5:
        if choice[1] == "trump":
            rootGiveTrump(choice, player)
    else:
        print("Invalid input.")


def rootGiveCard(choice: list[str], player: Player) -> None:
    try:
        card: int = int(choice[2])
        trumpReceiveX_Card(player, card, False)
    except ValueError:
        print("Invalid input.")


def rootGiveTrump(choice: list[str], player: Player) -> None:
    try:
        amount: int = int(choice[4])
        for trump in game.all_trumps:
            if trumpBaseName(trump).lower() == choice[2]:
                for i in range(amount):
                    player.trumps.append(deepcopy(trump))
                print(f"{trump.name} added to {make_possessive(player.name)} deck {amount} times.")
    except ValueError:
        print("Invalid input.")


# ---    --- --- ---

# ? Round end func
def roundEnd() -> None:
    plyr_total = cardTotal(plyr)["total"]
    bot_total = cardTotal(bot)["total"]
    print()
    print("Result...")
    for i in range(3):
        sleep(1)
        print("...")
    print(f"{bot.name}'s cards:")
    for i in bot.cards:
        print(f"{i.number}", end=" | ")
    print()
    print()
    print(f"{plyr.name}: {plyr_total}/{colored(str(game.state.goal), RED)}")
    print(f"{bot.name}: {bot_total}/{colored(str(game.state.goal), RED)}")
    print()
    roundWin(plyr_total, bot_total)
    roundCleanUp()

    for i in range(2):
        print()


def roundCleanUp() -> None:
    # return cards before dealing new ones
    game.available_cards.clear()
    plyr.cards.clear()
    bot.cards.clear()
    game.all_cards = create_deck()
    game.available_cards = list(game.all_cards)
    for card in game.available_cards:
        card.is_hidden = False
    # clear all active trumps
    game.active_trumps.clear()
    plyr.active_trumps.clear()
    bot.active_trumps.clear()
    # reset plyr actions
    game.state.plyr_last_action = ""
    game.state.plyr_pass_count = 0
    game.state.plyr_hit_count = 0
    game.state.glance_used = False
    # reset all bot feels
    for feel in game.feels:
        feel.reset()

    game.state.pass_counter = 0


# func for getting winner of round
def roundWin(plyr_total: int, bot_total: int) -> None:
    plyr_bust = plyr_total > game.state.goal
    bot_bust = bot_total > game.state.goal
    loser = None

    winner = roundWinCheck(plyr_bust, bot_bust, plyr_total, bot_total)

    if winner is not None:
        print(colored(f"{winner.name} wins.", GOLD))
        loser = roundLoser(winner)
    else:
        game.state.bot_consecutive_losses = 0
        game.state.bot_consecutive_wins = 0

    bless_in_play = next((t for t in game.active_trumps if trumpBaseName(t) == "Bless"), None)
    if winner is not None and loser is not None and bless_in_play:
        if bless_in_play.owner is not winner:
            trumpBlessActivate(loser, bless_in_play)
            return

    if winner is not None and loser is not None:
        sleep(2)
        sawMove(winner, loser)


def roundWinCheck(plyr_bust: bool, bot_bust: bool, plyr_total: int, bot_total: int) -> Player | None:
    winner = None

    if plyr_bust and bot_bust:
        print("Both bust - no winner.")
        game.stats.plyr_bust_count += 1
        game.stats.bot_bust_count += 1
    elif plyr_bust:
        winner = bot
        game.stats.plyr_bust_count += 1
    elif bot_bust:
        winner = plyr
        game.stats.bot_bust_count += 1
    else:
        plyr_diff = abs(game.state.goal - plyr_total)
        bot_diff = abs(game.state.goal - bot_total)
        if plyr_diff < bot_diff:
            winner = plyr
            game.stats.plyr_win_count += 1
        elif bot_diff < plyr_diff:
            winner = bot
            game.stats.bot_win_count += 1
        else:
            print("Tie - no winner.")

    return winner


def roundLoser(winner) -> Player | None:
    loser: Player | None = None

    if winner is plyr:
        loser: Player = bot
        game.state.bot_consecutive_losses += 1
        game.state.bot_consecutive_wins = 0
        bot.target_level -= 0.15 * min(game.state.bot_consecutive_losses, 4)  # panic compounds
    elif winner is bot:
        loser = plyr
        game.state.bot_consecutive_wins += 1
        game.state.bot_consecutive_losses = 0
        bot.target_level += 0.15 * min(game.state.bot_consecutive_wins, 4)  # confidence compounds

    return loser


# func for moving the saw after game ends
def sawMove(winner: Player, loser: Player) -> None:
    if winner is plyr:
        addition: bool = True
    else:
        addition = False

    sawMoveGraphic(addition, loser, winner)


def sawMoveGraphic(add: bool, loser: Player, winner: Player) -> None:
    # 1. DRAW CURRENT STATE FIRST
    clearScreen()
    drawSawBoard(game.state.bet + 1, "◀", loser)  # no movement indicator yet
    sleep(1)

    for moves_left in range(game.state.bet, 0, -1):

        # 2. THEN MOVE
        if add:
            game.state.saw += 1
            SAW_DR = "▼"
        else:
            game.state.saw -= 1
            SAW_DR = "▲"

        if moves_left == 1:
            SAW_DR = "◀"

        # 3. DRAW AFTER MOVE
        clearScreen()
        drawSawBoard(moves_left, SAW_DR, loser)
        checkGameEnd(add, loser, winner)
        sleep(1.5)


def drawSawBoard(moves_left: int, saw_symbol: str, loser: Player):
    for x in range(min(plyr.pos, bot.pos), max(plyr.pos, bot.pos) + 1):
        EMPTY_LINE = "▐ "
        SAW_POS = f"{saw_symbol}    {colored('SAW', RED)} [{moves_left - 1}]"
        PLYR_POS = f"━ {colored(plyr.name, plyr.color)} ({plyr.pos})"
        BOT_POS = f"━ {colored(bot.name, bot.color)} ({bot.pos})"
        LOST: str = f"━ {colored(loser.name, B_RED + STRIKETHROUGH + BOLD)}"

        if x == loser.pos and x == game.state.saw:
            print(f"{EMPTY_LINE} {LOST}")
        elif x == plyr.pos:
            print(f"{EMPTY_LINE} {PLYR_POS}")
        elif x == bot.pos:
            print(f"{EMPTY_LINE} {BOT_POS}")
        elif x == game.state.saw:
            print(f"{EMPTY_LINE} {SAW_POS}")
        else:
            print(f"{EMPTY_LINE}")


def checkGameEnd(addition: bool, loser: Player, winner: Player) -> None:
    if (addition and game.state.saw >= loser.pos) or (not addition and game.state.saw <= loser.pos):
        sleep(1)
        print()
        print(colored(f"  ══ GAME OVER ══", BOLD + GOLD))
        print()
        print(colored(f"  {winner.name} wins!", GOLD + BOLD))
        print()
        showStats()
        print()
        input("Press enter to exit...")
        exit()


def showStats() -> None:
    percent_plyr_won: str = f"{game.stats.plyr_win_count / game.state.round_total:.0%}"
    percent_plyr_lost: str = f"{game.stats.plyr_bust_count / game.state.round_total:.0%}"
    percent_bot_won: str = f"{game.stats.bot_win_count / game.state.round_total:.0%}"
    percent_bot_lost: str = f"{game.stats.bot_bust_count / game.state.round_total:.0%}"

    print(colored(f"  Rounds played: {game.state.round_total}", WHITE))
    print()
    print(colored(f"    {plyr.name.upper()}:\n"
                  f"       Rounds won: {game.stats.plyr_win_count} ({percent_plyr_won})\n"
                  f"       Times busted: {game.stats.plyr_bust_count} ({percent_plyr_lost})\n"
                  f"       Hits: {game.stats.plyr_hits}\n"
                  f"       Passes: {game.stats.plyr_pass}\n"
                  f"       Trumps used: {game.stats.plyr_trumps_used}", WHITE))
    print()
    print(colored(f"    {bot.name.upper()}:\n"
                  f"       Rounds won: {game.stats.bot_win_count} ({percent_bot_won})\n"
                  f"       Times busted: {game.stats.bot_bust_count} ({percent_bot_lost})\n"
                  f"       Hits: {game.stats.bot_hits}\n"
                  f"       Passes: {game.stats.bot_pass}\n"
                  f"       Trumps used: {game.stats.bot_trumps_used}", WHITE))


# ---    --- --- ---

# func to get the opponent in another func
def getOpponent(player: Player) -> Player:
    return bot if player is plyr else plyr


def sawDistanceBotUrgency() -> float:
    """
    returns a float showing the danger of the saw, the higher the number the closer the saw is.

    currently unused.
    """
    total_span = abs(bot.pos - plyr.pos)
    if total_span == 0:
        return 1.0  # degenerate: treat as maximum urgency
    saw_dist = abs(game.state.saw - bot.pos)
    return max(0.0, 1.0 - (saw_dist / total_span))


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
# ? BOT FUNCS

# ---    --- --- ---
def botTurn() -> None:
    game.state.game_changed = False
    if game.state.bot_sleep:
        sleep(r.uniform(0.5, 2))

    match bot.difficulty:
        case 1:
            botTurnV1()
        case 2:
            botTurnV2()
        case 3:
            botTurnV3()
        case 4:
            botTurnV4()
        case 5:
            botTurnV5()
        case _:
            raise ValueError("This Bot version doesn't exist.")


# func for the turn of the bot (very basic)
def botTurnV1() -> None:
    if cardTotal(bot)["total"] < game.state.goal - 5:
        hitTurn(bot)
    else:
        passTurn(bot)
    game.state.turn_total += 1


# advanced full bot turn
def botTurnV2() -> None:
    botDriftLevel()
    botUpdateFeel()
    botChooseTrumpBASIC()
    sleep(1)
    if botRiskFinal():
        hitTurn(bot)
    else:
        passTurn(bot)
    game.state.turn_total += 1

    if game.root:
        print(f"Level: {bot.level}")


# more advanced bot turn using predictions
def botTurnV3() -> None:
    botDriftLevel()
    botUpdateFeel()
    botChooseTrumpV2()
    hit_score = evaluateHit()
    pass_score = evaluatePass()

    if game.root:
        print(f"Level: {bot.level}")
        print(f"Pass score: {pass_score}")
        print(f"Hit score: {hit_score}")
        print()

    sleep(1)

    if hit_score > pass_score:
        hitTurn(bot)
    else:
        passTurn(bot)

    game.state.turn_total += 1


# fourth bot, using emotions, trumps and predictions
def botTurnV4() -> None:
    botDriftLevel()
    botUpdateFeel()
    botChooseTrumpV2()

    hit_now = evaluateHit()
    pass_now = evaluatePass()
    hit_future = simulateHitOutcome()  # what hitting leads to
    pass_future = simulatePassOutcome()  # what passing leads to accounting for opponent

    # blend immediate and future scores
    # weight: 70% immediate, 30% future
    future_weight = 0.2 + (bot.level / 2.0) * 0.2  # 0.2 at level 0, 0.4 at level 2
    immediate_weight = 1.0 - future_weight
    hit_score = hit_now * immediate_weight + hit_future * future_weight
    pass_score = pass_now * immediate_weight + pass_future * future_weight

    if game.root:
        print(f"Level: {bot.level:.3f}  Emotion: {botSetEmotion()}  Target Level: {bot.target_level:.3f}")
        print(f"Hit:  now={hit_now:.2f}  future={hit_future:.2f}  blended={hit_score:.2f}")
        print(f"Pass: now={pass_now:.2f}  future={pass_future:.2f}  blended={pass_score:.2f}")
        print()

    sleep(1)

    if hit_score > pass_score:
        hitTurn(bot)
    else:
        passTurn(bot)

    game.state.turn_total += 1


# final bot, using emotions, trumps and predictions as well as combos
def botTurnV5() -> None:
    botDriftLevel()
    botUpdateFeel()
    botChooseTrumpV3()

    hit_now = evaluateHit()
    pass_now = evaluatePass()
    hit_future = simulateHitOutcome()  # what hitting leads to
    pass_future = simulatePassOutcome()  # what passing leads to accounting for opponent

    # blend immediate and future scores
    # weight: 70% immediate, 30% future
    future_weight = 0.2 + (bot.level / 2.0) * 0.2  # 0.2 at level 0, 0.4 at level 2
    immediate_weight = 1.0 - future_weight
    hit_score = hit_now * immediate_weight + hit_future * future_weight
    pass_score = pass_now * immediate_weight + pass_future * future_weight

    if game.root:
        print(f"Level: {bot.level:.3f}  Emotion: {botSetEmotion()}  Target Level: {bot.target_level:.3f}")
        print(f"Hit:  now={hit_now:.2f}  future={hit_future:.2f}  blended={hit_score:.2f}")
        print(f"Pass: now={pass_now:.2f}  future={pass_future:.2f}  blended={pass_score:.2f}")
        print()

    sleep(1)

    if hit_score > pass_score:
        hitTurn(bot)
    else:
        passTurn(bot)

    game.state.turn_total += 1


# ---    --- --- ---

# func for using feel
def botUpdateFeel() -> None:
    for feel in game.feels:
        feel.trigger = False

    bot_diff = abs(game.state.goal - cardTotal(bot)["total"])
    plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
    bot_total = cardTotal(bot)["total"]
    risk = botRiskScore()
    saw_distance = abs(game.state.saw - bot.pos)
    saw_distance_plyr = abs(game.state.saw - plyr.pos)

    # lost the lead this turn
    if game.feel_lost_lead.can_trigger:
        if bot_diff > plyr_diff:
            game.feel_lost_lead.activate(-0.2, bot, game)
            game.feel_gain_lead.reset()

    # gained the lead this turn
    if game.feel_gain_lead.can_trigger:
        if bot_diff < plyr_diff:
            game.feel_gain_lead.activate(0.2, bot, game)
            game.feel_lost_lead.reset()

    # high bust risk
    if game.feel_bust_risk.can_trigger and risk < 0.2:
        game.feel_bust_risk.activate(-0.15, bot, game)
    elif not game.feel_bust_risk.can_trigger and risk > 0.2:
        game.feel_bust_risk.reset()

    # winning
    if game.feel_winning.can_trigger and bot_diff < plyr_diff - 3:
        game.feel_winning.activate(0.2, bot, game)
    elif not game.feel_winning.can_trigger and not (bot_diff < plyr_diff - 3):
        game.feel_winning.reset()

    # few cards left
    if game.feel_low_cards.can_trigger and len(game.available_cards) <= 3:
        game.feel_low_cards.activate(-0.1, bot, game)
    elif not game.feel_low_cards.can_trigger and len(game.available_cards) > 3:
        game.feel_low_cards.reset()

    # hit goal
    if game.feel_hit_goal.can_trigger and bot_total == game.state.goal:
        game.feel_hit_goal.activate(0.3, bot, game)

    # saw close
    if game.feel_saw_danger.can_trigger and saw_distance <= 2:
        game.feel_saw_danger.activate(-0.5, bot, game)
        bot.level -= 0.25
    elif not game.feel_saw_danger.can_trigger and saw_distance > 2:
        game.feel_saw_danger.reset()

    # saw near player
    if game.feel_saw_near_plyr.can_trigger and saw_distance_plyr <= 2:
        game.feel_saw_near_plyr.activate(0.5, bot, game)
        bot.level += 0.25
    elif not game.feel_saw_near_plyr.can_trigger and saw_distance_plyr > 2:
        game.feel_saw_near_plyr.reset()

    # bet too high
    if game.feel_high_bet.can_trigger and game.state.bet >= 4:
        game.feel_high_bet.activate(0.0, bot, game)
        # Confident bot gets excited by high stakes; others get nervous
        if botSetEmotion() in ["Confident", "Overconfident"]:
            bot.target_level += 0.1
        else:
            bot.target_level -= 0.2
    elif not game.feel_high_bet.can_trigger and game.state.bet < 4:
        game.feel_high_bet.reset()

    botLevelClamp()


# func for slowly drifting the mood
def botDriftLevel() -> None:
    # slowly move current level toward target
    drift_speed: float = max(0.03, abs(bot.target_level - bot.level) * 0.25)

    if bot.level < bot.target_level:
        bot.level = min(bot.level + drift_speed, bot.target_level)
    elif bot.level > bot.target_level:
        bot.level = max(bot.level - drift_speed, bot.target_level)
    botLevelClamp()


# ---    --- --- ---
# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------
def trumpBaseName(trump: Trump) -> str:
    # strip prefix to simplify name
    return trump.name.split(" ", 1)[-1] if " " in trump.name else trump.name


# func for choosing the trump for bot BASIC
def botChooseTrumpBASIC() -> None:
    if not bot.trumps:
        return

    # prioritize defensive trumps while losing, so that the loss will be minimal if bot loses
    # or allow way to turn the round
    # around prioritize aggressive trumps while winning, to trip the player up and stay in the lead/make the
    # punishment harder for the player if they lose
    bot_diff = abs(game.state.goal - cardTotal(bot)["total"])
    plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
    if bot_diff > plyr_diff:  # bot is losing
        preferred = [t for t in bot.trumps if
                     trumpBaseName(t) in ["Shield", "Shield+", "Perfect Draw", "Bless", "Return", "Destroy",
                                          "Reincarnation", "Friendship"]]
    elif game.state.pass_counter >= 1:
        # Last chance — prefer direct disruption to bet manipulation
        preferred = [t for t in bot.trumps if trumpBaseName(t) in ["Remove", "Disservice"]]
        if not preferred:
            preferred = [t for t in bot.trumps if trumpBaseName(t) in ["Once-Up", "Twice-Up"]]
    else:
        preferred = [t for t in bot.trumps if trumpBaseName(t) in ["Once-Up", "Twice-Up", "Remove", "Disservice"]]
    if preferred:
        chosen = r.choice(preferred)
        useTrump(chosen, bot)
        print(f"{colored(bot.name, bot.color)} used {chosen.name}.")
    elif r.random() < 0.3:
        chosen = r.choice(bot.trumps)
        useTrump(chosen, bot)
        print(f"{colored(bot.name, bot.color)} used {chosen.name}.")


# choose trump v2 for bot turn v3
def botChooseTrumpV2() -> None:
    if not bot.trumps:
        return

    emotion: str = botSetEmotion()
    scored: list = []
    for t in bot.trumps:
        scored.append((t, evaluateTrump(t, emotion)))

    best: list = max(scored, key=lambda x: x[1])

    # lower threshold for desperate/overconfident bots
    threshold = 1.0 if bot.level < 0.5 or bot.level > 1.7 else 1.5

    if best[1] > threshold:
        print(f"{colored(bot.name, bot.color)} used {colored(best[0].name, UNDERLINE)}.")
        useTrump(best[0], bot)

    if game.root:
        scored_readable: list = []
        for t in scored:
            scored_readable.append(t[0].name)
        print(f"ChooseTrumpV2:  Scored: {scored_readable}")
        print(f"ChooseTrumpV2:  Best Trump: {best[0].name}")


def botChooseTrumpV3() -> None:
    """
    Full combo-aware trump selection for V5.

    1. Find the best single trump or ordered pair using findBestCombo().
    2. Execute the sequence.
    3. After generative trumps (Reincarnation, Friendship), check for
       an immediate chain play.

    Falls back cleanly to single-trump behavior when no combo exists
    or when running at lower difficulty.
    """
    if not bot.trumps:
        return

    emotion: str = botSetEmotion()
    combo, combo_score = findBestCombo(emotion)

    if not combo:
        # Fall back to V2
        if game.root:
            print("Falling back to V2.")
        botChooseTrumpV2()
        return  # nothing clears the threshold

    for trump in combo:
        if trump not in bot.trumps:
            continue  # guard: trump may have been auto-removed or invalidated

        print(f"{colored(bot.name, bot.color)} used {colored(trump.name, UNDERLINE)}.")
        useTrump(trump, bot)

        # After a generative trump, check for an opportunistic chain
        if trumpBaseName(trump) in _GENERATIVE_TRUMPS:
            chainTrumpsAfterGenerative(emotion)

        # Small delay between combo trumps so the player can follow what's happening
        sleep(0.5)


# ──────────────────────────────────────────────────────────────────────────────
# TRUMP SCORING SYSTEM
#
# How this works:
#   Each _score_* function evaluates ONE trump from the bot's perspective.
#   They all receive the same four context values so the dispatch table can
#   call them all identically — no special-casing in the router.
#
#   bt      — bot's current true total (after ace adjustment)
#   diff    — how far the bot still needs to go  (goal - bt)
#              positive = bot needs more cards
#              zero     = bot is exactly at goal
#              negative = bot has bust (shouldn't normally happen at score time)
#   risk    — botRiskScoreV2(): fraction of drawable cards that won't bust the bot
#              0.0 = certain bust if drawn, 1.0 = all cards are safe
#   emotion — botSetEmotion(): current emotional state string
#
# Score interpretation (rough guide):
#   0.0        — don't use this trump (neutral / actively bad situation)
#   1.0 – 1.5  — mildly useful, threshold for desperate/overconfident bots
#   1.5 – 3.0  — clearly useful, threshold for normal bots
#   4.0 – 6.0  — highly valuable, use as soon as possible
# ──────────────────────────────────────────────────────────────────────────────

def scoreATBetRaise(base: str, ours: bool, bt: int) -> float:
    score: float = 0.0

    if base in ("Once-Up", "Twice-Up"):
        multiplier = 1 if base == "Once-Up" else 2
        if not ours:
            # Opponent raised the bet. Destroying it saves us from the
            # inflated stakes if we lose — always a good deal.
            score += 2.5 * multiplier
        else:
            # We raised the bet. Destroying our own trump un-raises it.
            # Only acceptable if we're losing and want to reduce punishment.
            bot_diff = abs(game.state.goal - bt)
            plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
            if bot_diff > plyr_diff:
                score += 0.5  # losing: softening the blow is okay
            else:
                score -= 2.0 * multiplier  # winning: never cancel our advantage

    return score


def scoreATBetLower(base: str, ours: bool, bt: int) -> float:
    score: float = 0.0

    if base in ("Shield", "Shield+"):
        multiplier = 1 if base == "Shield" else 2
        if not ours:
            # Opponent lowered the bet. Removing it restores higher stakes.
            # Only good for us if we're currently winning.
            bot_diff = abs(game.state.goal - bt)
            plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
            if bot_diff < plyr_diff:
                score += 1.5 * multiplier  # winning → higher stakes help us
            else:
                score -= 1.0  # losing → lower bet is fine for us too
        else:
            # Our own protection. Almost never worth removing.
            score -= 3.0 * multiplier

    return score


def scoreATBless(base: str, ours: bool, bt: int) -> float:
    score: float = 0.0

    if base == "Bless":
        if not ours:
            # Opponents Bless means they survive one loss for free.
            # Destroying it before we win a round is extremely valuable.
            score += 5.0
            # Extra urgency if we're close to winning the round right now
            bot_diff = abs(game.state.goal - bt)
            plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
            if bot_diff < plyr_diff:
                score += 1.0  # about to win — their Bless would waste it
        else:
            # Never destroy our own safety net.
            score -= 6.0

    return score


def scoreATBloodshed(base: str, ours: bool) -> float:
    score: float = 0.0

    if base == "Bloodshed":
        if not ours:
            # Opponent used Bloodshed: they destroyed something and raised
            # the bet. Removing their Bloodshed un-raises the bet by 1.
            score += 1.5
        else:
            # Undo our own +1 bet — mild penalty, usually not worth it.
            score -= 1.0

    return score


def scoreATGoFor(base: str, ours: bool, bt: int) -> float:
    score: float = 0.0

    if base in _GO_FOR_NAMES:
        new_goal = int(base.split()[-1])  # "Go for 17" → 17
        plyr_vis = cardTotal(plyr)["visible"]

        # Safety: if we're already over the new goal we can't be scored
        # usefully, but the trump is already active so focus on removal.
        new_bot_diff = abs(new_goal - bt)
        new_plyr_diff = abs(new_goal - plyr_vis)

        if not ours:
            # Opponent changed the goal. Is it hurting us?
            if new_bot_diff > new_plyr_diff:
                # The new goal favors them — remove it
                score += 3.0
            elif new_bot_diff < new_plyr_diff:
                # The new goal actually favors us — keep it
                score -= 2.0
        else:
            # We changed the goal. Has the situation shifted against us?
            if new_bot_diff > new_plyr_diff:
                # The goal we set now helps them more — remove it
                score += 1.5
            else:
                # Still beneficial for us — protect it
                score -= 2.5

    return score


def scoreActiveTrump(trump: Trump) -> float:
    """
    Evaluate how beneficial it would be to REMOVE the given trump from
    the active pile. Used by _score_bloodshed, _score_destroy, and
    _score_reincarnation to decide whether destroying the active trump
    is actually advantageous.

    Positive  → removing this benefits the bot (opponent's harmful trump,
                or our own trump that's become a liability)
    Negative  → removing this hurts the bot (our useful trump,
                or opponent's trump that's actually helping us)
    Zero      → neutral or irrelevant
    """
    bt = cardTotal(bot)["total"]
    base = trumpBaseName(trump)
    ours = trump.owner is bot
    emotion = botSetEmotion()
    score = 0.0

    # ── Bet-raising trumps (Once-Up, Twice-Up) ──────────────────────────────
    bet_raise = scoreATBetRaise(base, ours, bt)
    score += bet_raise

    # ── Bet-lowering trumps (Shield, Shield+) ────────────────────────────────
    bet_lower = scoreATBetLower(base, ours, bt)
    score += bet_lower

    # ── Bless ────────────────────────────────────────────────────────────────
    bless_active = scoreATBless(base, ours, bt)
    score += bless_active

    # ── Bloodshed ────────────────────────────────────────────────────────────
    bloodshed_active = scoreATBloodshed(base, ours)
    score += bloodshed_active

    # ── Go-For trumps ────────────────────────────────────────────────────────
    go_for_active = scoreATGoFor(base, ours, bt)
    score += go_for_active

    # ── Emotion modifiers ────────────────────────────────────────────────────
    # Desperate bots amplify any genuine positive — they'll take any edge.
    if emotion == "Desperate" and score > 0:
        score *= 1.3
    # Overconfident bots underestimate the cost of destroying their own assets.
    elif emotion == "Overconfident" and score < 0:
        score *= 0.5

    return score


def scorePreviousActiveTrump() -> float:
    """
    Returns the score of the trump that would become the new top of the
    active pile AFTER the current top is destroyed.

    A high positive value here means the newly-exposed trump is also
    harmful — so destroying the top trump fixes one problem but reveals
    another. A negative value means the newly-exposed trump is beneficial
    to the bot, so destruction is doubly safe.

    Returns 0.0 if there is no second trump in the pile.
    """
    if len(game.active_trumps) < 2:
        return 0.0
    return scoreActiveTrump(game.active_trumps[-2])


# noinspection PyUnusedLocal
def _score_perfect_draw(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Perfect Draw gives the exact card needed to hit the goal.
    It's only genuinely useful if that card actually exists in the deck.
    A desperate or anxious bot values this extra highly because it's a
    guaranteed safe play when it would otherwise be too scared to hit.
    """
    score = 0.0

    # Check whether the exact card we need is still available.
    # diff = goal - bt, so a card of value diff would bring us exactly to goal.
    available_numbers = [c.number for c in game.available_cards]
    card_available = diff in available_numbers

    if len(game.available_cards) <= 3 and card_available:
        score += 2.0  # low deck amplifier
    if card_available:
        score += 5.0  # base value for guaranteed draw

    # Anxious/desperate bots value certainty over probability, so they
    # prioritize this even more than a confident bot would.
    if emotion in ("Desperate", "Anxious"):
        score += 2.0

    return score


# noinspection PyUnusedLocal
def _score_shield(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Shield and Shield+ lower the bet, reducing how far the saw moves if we lose.
    This is most valuable when the bet is already high — at bet=1 or 2, lowering
    it saves almost nothing. At bet=4 or more, a loss is genuinely dangerous.

    Anxious and desperate bots are more loss-averse, so they value this more.
    Note: Shield and Shield+ share this scorer — both reduce the bet, just
    by different amounts. The amount itself is handled by the effect lambda,
    not by the score function.
    """
    score = 0.0

    # Only worth considering if the bet is meaningfully high.
    if game.state.bet >= 3:
        score += 3.0

    # A scared bot wants to reduce downside risk more than a confident one.
    if emotion in ("Anxious", "Desperate"):
        score += 2.0

    if game.state.bot_consecutive_losses >= 3:
        # Losing streak — defensive insurance becomes much more valuable
        score += 1.5

    return score


# noinspection PyUnusedLocal
def _score_raise_bet(bt: int, diff: int, risk: float, emotion: str, base: str) -> float:
    """
    Once-Up and Twice-Up raise the bet, amplifying the saw movement when
    someone wins. This is aggressive — it's only smart to do this when the
    bot expects to win the round (i.e. is closer to the goal than the player).

    diff < plyr_diff means the bot is closer to the goal, so raising the
    stakes is favorable.

    A confident/overconfident bot uses this to press its advantage.
    """
    score = 0.0

    # Compare how far each player is from the goal.
    # If the bot is closer, winning is likely, so raising the bet is beneficial.
    plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
    if diff < plyr_diff:
        score += 3.0

    # Emotionally aggressive bots want to maximize their winning potential.
    if emotion in ("Confident", "Overconfident"):
        score += 2.0

    # Check if winning this round at the current (or raised) bet ends the game
    winning_bet = game.state.bet + (1 if base == "Once-Up" else 2)
    if abs(game.state.saw - plyr.pos) <= winning_bet and diff <= plyr_diff:
        score += 6.0  # if I win and the saw reaches them, it's over

    bless_active = any(trumpBaseName(t) == "Bless" and t.owner is not bot for t in game.active_trumps)
    if bless_active:
        score -= 2.0  # raising the bet only helps THEM — their Bless negates our next win

    return score


# noinspection PyUnusedLocal
def _score_number_card(trump_name: str, bt: int, diff: int) -> float:
    """
    The x-Card trumps (2 through 7) give a specific numbered card directly.
    This is essentially a Perfect Draw for lower numbers — best when the exact
    card matches what we need, still useful when it moves us closer without busting.

    Special case: if drawing the card would bust us, the trump becomes worthless.

    Note: this scorer doesn't receive 'risk' or 'emotion' because its value
    is purely about the specific card number relative to our current total.
    """
    score = 0.0

    # Extract the card number from the trump name.
    # After emoji stripping, the name is "2-Card", "3-Card" etc.
    # So name[0] gives us the digit character.
    card_num = int(trump_name[0])

    # Check if card is even available
    card_exists: bool = any(c.number == card_num for c in game.available_cards)
    if not card_exists:
        # Card doesn't exist, useless.
        return 0.0

    if card_num == diff:
        # This card brings us exactly to the goal — maximum value.
        score += 4.0
    elif card_num < diff:
        # This card moves us closer without hitting the goal — still useful.
        score += 1.0

    # If drawing this card would push us over the goal, it's worthless.
    if card_num + bt > game.state.goal:
        score = 0.0

    return score


# noinspection PyUnusedLocal
def _score_bless(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Bless lets the bot survive one loss without the saw moving.
    It's essentially a free pass — most valuable when the saw is close
    to the bot's position, because one bad round could end the game.

    Anxious and desperate bots prioritize survival over winning,
    so they value this trump very highly.
    """
    score = 0.0

    # Scared bots want insurance against losing.
    if emotion in ("Anxious", "Desperate"):
        score += 4.0

    # If the saw is close to the bot's position, one loss could be terminal.
    # The closer the saw, the more valuable a get-out-of-jail trump is.
    saw_dist = abs(game.state.saw - bot.pos)
    if saw_dist <= 3:
        score += 2.0  # urgently valuable
    elif saw_dist <= 5:
        score += 0.5  # moderately valuable even if not immediate danger

    if game.state.bot_consecutive_losses >= 3:
        # Losing streak — defensive insurance becomes much more valuable
        score += 1.5

    bot_diff = abs(game.state.goal - bt)
    plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])

    if saw_dist <= game.state.bet + 1:
        score *= 2.0  # If we lose this it might be lethal, maybe use it just to be safe.

    elif bot_diff < plyr_diff:
        # We're currently winning. Using Bless now is premature — save it for when we need it.
        score *= 0.5  # halve the score; the defense is wasted if we win anyway
    elif bot_diff > plyr_diff + 5:
        # We're losing badly. Bless is the only guaranteed way to survive.
        score += 2.0

    return score


# noinspection PyUnusedLocal
def _score_bloodshed(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Bloodshed destroys the most recently placed active trump AND raises the bet.
    It's a double-effect: offensive (removes opponent's advantage) + aggressive
    (increases stakes).

    It's most powerful when the last active trump belongs to the opponent AND
    it's a bet-raising trump — destroying their Once-Up/Twice-Up while also
    adding +1 to the bet ourselves is a significant swing.

    Overconfident bots like Bloodshed simply because it raises the bet,
    even if there's no ideal trump to destroy.

    If there are no active trumps at all, this does nothing useful — skip it.
    """
    # Can't destroy what isn't there.
    if not game.active_trumps:
        return 0.0

    # Core value: how much does destroying the top active trump help us?
    top_value = scoreActiveTrump(game.active_trumps[-1])
    prev_value = scorePreviousActiveTrump()

    destroy_value = top_value - prev_value * 0.7

    # Bloodshed also raises the bet — bonus if we're currently winning
    plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
    bet_bonus = 2.0 if diff < plyr_diff else 0.0

    # Overconfident bots like Bloodshed for the bet raise alone
    if emotion == "Overconfident":
        bet_bonus += 1.5

    return bet_bonus + max(0.0, destroy_value)


# noinspection PyUnusedLocal
def _score_destroy(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Destroy removes the most recently placed active trump with no side effects.
    Most valuable when that trump belongs to the opponent and is actively
    hurting the bot (bet raise, goal change, etc.).

    Unlike Bloodshed, it doesn't raise the bet — it's a pure counter-play tool.
    Still has mild value even if the last trump is the bot's own, as it can
    remove a trump that has become unhelpful (e.g. a goal change that no
    longer favors us).
    """
    if not game.active_trumps:
        return 0.0

    top_value = scoreActiveTrump(game.active_trumps[-1])
    prev_value = scorePreviousActiveTrump()

    destroy_value = top_value - prev_value * 0.7
    return max(0.0, destroy_value)


# noinspection PyUnusedLocal
def _score_reincarnation(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Reincarnation destroys the last active trump AND draws a new random one.
    It's Destroy plus a bonus card — almost always useful if there's something
    worth destroying.

    Desperate bots value the random new trump as a lifeline — they're willing
    to gamble on getting something useful when the current hand has nothing good.
    """
    score = 0.0

    # How much will destroying the trump help us?
    destroy_value: float = 0.0

    if not game.active_trumps:
        destroy_value = 0.0
    else:
        top_value = scoreActiveTrump(game.active_trumps[-1])
        prev_value = scorePreviousActiveTrump()

        destroy_value = top_value - prev_value * 0.7

    score_destroy_value = max(0.0, destroy_value)

    # Desperate bots see the random draw as a last hope.
    if emotion == "Desperate":
        score += 1.5

    # Low on trumps, need a bit of refueling
    if len(bot.trumps) <= 2:
        score += 1

    return score + score_destroy_value


# noinspection PyUnusedLocal
def _score_hush(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Hush draws a hidden card — the card's number is unknown to the opponent,
    but we still draw it. This is essentially a speculative hit.

    The key insight: Hush only makes sense when the risk of hitting is low,
    because you're still drawing a random card — you just hide it.
    If most available cards would bust you, Hush is just a disguised gamble.

    It has marginal value in dangerous situations for bluffing — the opponent
    may think you're safer than you are — but that's hard to model precisely.
    """
    # Only worth it when the deck is relatively safe to draw from.
    # risk < 0.3 means fewer than 30% of cards are safe — that's actually
    # high risk, so we use it sparingly even then.
    if risk >= 0.3:
        # Safe-ish to draw; hiding the card has bluffing value
        return 1.0 + risk * 0.5  # scales with how safe the draw is
    return 0.0


# noinspection PyUnusedLocal
def _score_refresh(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Refresh clears our entire hand and deals two new cards.
    It's a drastic reset — most valuable in extreme situations.

    Best case: we've already bust (total over goal). Refresh is literally
    the only way to recover from a bust mid-round, so it's worth almost
    anything in that state.

    Second best: we're very close to busting. A fresh hand with two random
    cards has a reasonable chance of giving us a better starting position.

    Weak case: we're far from the goal. Two random cards might not help much,
    but it's at least an option.
    """
    # Never discard a good or near-perfect position
    if bt == game.state.goal:
        return 0.0
    if diff == 1:  # one card away — hitting to exact goal is very likely
        return 0.0

    if bt > game.state.goal:
        return 6.0
    if bt > game.state.goal - 3:
        return 2.0
    if diff > 10:
        return 1.0
    return 0.0


# noinspection PyUnusedLocal
def _score_remove(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Remove takes the last card from the opponent's deck and discards it.
    This is most valuable when the opponent is close to the goal — removing
    their best/last card could leave them worse off or even bust them if
    that card was bringing them down from a near-bust position.

    Confident bots use this as an offensive harassment tool even when the
    opponent isn't in an immediately dangerous position.
    """
    score = 0.0

    if not plyr.cards:
        return 0.0  # nothing to remove

    plyr_visible = cardTotal(plyr)["visible"]
    plyr_diff = abs(game.state.goal - plyr_visible)

    if plyr_diff <= 2:
        # Player is very close to the goal — their last card is probably crucial.
        # Removing it could spoil a near-perfect position.
        score += 4.0
    elif plyr_diff <= 5:
        # Player is reasonably close — disruption still has value.
        score += 1.5

    elif emotion in ("Confident", "Overconfident"):
        # Even in less critical situations, aggressive bots like to harass.
        score += 2.0

    if game.state.pass_counter >= 1:
        # One more pass and the round ends. This is the last window for disruption.
        score += 2.5

    return score


# noinspection PyUnusedLocal
def _score_return(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Return sends our last drawn card back to the available deck.
    This is most useful after a bad draw — specifically, when our total
    is now very close to busting, and we want to undo the damage.

    Think of it as a mulligan for the last card: only worth it if the
    card genuinely hurt us.
    """
    if bt > game.state.goal:
        return 5.0  # Busted — returning the last card is the only non-Refresh recovery

    if bt > game.state.goal - 2:
        return 3.0  # Worth using if we're within 2 of busting — meaning our last card was risky.

    return 0.0


# noinspection PyUnusedLocal
def _score_exchange(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Exchange swaps our most recent card with the opponent's most recent card.
    This has two components:
      1. We get a smaller card (better for us if we're close to busting)
      2. They get a larger card (might push them closer to bust)

    Worth doing when the player's last card is smaller than ours — we get
    something that helps us and give them something that might hurt them.

    Special jackpot case: if swapping would bring us exactly to the goal,
    that's an even better reason to exchange.
    """
    score: float = 0.0

    if not bot.cards or not plyr.cards:
        return 0.0

    bc: int = bot.cards[-1].number
    pc: int = plyr.cards[-1].number

    # Check the jackpot case: would the swap bring us exactly to goal?
    # bt - bc (remove our last card) + pc (add their last card) = new total
    exchange_result: int = bt - bc + pc
    if exchange_result == game.state.goal:
        score += 4.0  # swap lands us perfectly on goal — obvious choice

    # Standard case: player's card is smaller than ours.
    # We gain a smaller card; they absorb a larger one.
    elif pc < bc:
        gain = bc - pc
        score += min(gain * 0.5, 3.0)  # scale with the difference, cap at 3
        if emotion in ("Confident", "Overconfident"):
            score += 0.5  # aggressive bots like the offensive value
        plyr_vis = cardTotal(plyr)["visible"]
        # Would giving them our large card cause them to bust?
        if plyr_vis - plyr.cards[-1].number + bc > game.state.goal:
            # The swap would bust the player (replace their card with our larger one)
            score += 3.5

    return score


# noinspection PyUnusedLocal
def _score_disservice(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Disservice forces the opponent to draw a random card.
    This is most powerful when the opponent is close to their goal — one
    more card might push them over.

    Confident bots use this offensively to apply pressure, even when the
    opponent isn't in immediate danger.
    """
    score = 0.0

    plyr_visible = cardTotal(plyr)["visible"]
    plyr_diff = abs(game.state.goal - plyr_visible)

    if plyr_diff <= 3:
        # Player is close to goal — any extra card has a real chance of busting them.
        score += 3.0
    elif plyr_diff <= 6:
        # Moderate pressure — still some chance of disrupting them.
        score += 1.0

    if game.state.pass_counter >= 1:
        # One more pass and the round ends. This is the last window for disruption.
        score += 2.5
        # If the forced card would likely bust them:
        plyr_vis = cardTotal(plyr)["visible"]
        safe_for_plyr = sum(1 for c in game.available_cards if c.number + plyr_vis <= game.state.goal)
        total_remaining = len(game.available_cards)
        if total_remaining > 0 and safe_for_plyr / total_remaining < 0.4:
            score += 2.0  # most cards would bust them, Disservice is nearly a guaranteed bust

    # Offensive bots want to keep pressing their advantage.
    if emotion in ("Confident", "Overconfident"):
        score += 1.5

    return score


# noinspection PyUnusedLocal
def _score_friendship(bt: int, diff: int, risk: float, emotion: str, name: str) -> float:
    """
    Friendship gives both players 2 trump cards each.
    This is a gamble — we get 2 new options, but so does the opponent.

    Worth considering when:
      1. We're desperate and need new options (any tool is better than nothing)
      2. We're low on trumps and want to replenish

    A confident bot generally shouldn't use this — giving the opponent
    2 trumps for free is not a great deal unless you really need the cards.
    """
    if emotion == "Desperate":
        return 2.0  # need something — anything — to change the situation

    if len(bot.trumps) <= 2:
        return 1.5  # running out of options, refueling is worthwhile

    return 0.0


def _score_go_for(trump_name: str, bt: int) -> float:
    """
    The Go-For trumps change the round's goal to 17, 24, or 27.
    This affects both players equally — so it's only worth using if the
    new goal is actually closer to our current total than the old goal was.

    Additionally, the new goal is more valuable if it would put us
    ahead of the player (closer to the new goal than they are).

    Safety check: if we're already over the new goal, using this trump
    would mean we're instantly bust at the new target — never do this.
    """
    new_goal = int(trump_name.split()[-1])  # "Go for 17" → 17

    # Never use a goal change that would bust us immediately.
    if bt > new_goal:
        return 0.0

    new_diff = abs(new_goal - bt)
    old_diff = abs(game.state.goal - bt)

    if new_diff < old_diff:
        # The new goal is closer to our total — this helps us.
        score = 3.0

        # Bonus: check if this puts us ahead of the player too.
        # We compare both sides against the new goal to see if the change benefits us.
        new_plyr_diff = abs(new_goal - cardTotal(plyr)["visible"])
        if new_diff < new_plyr_diff:
            score += 1.0  # we'd be winning under the new goal

        return score

    return 0.0


# ──────────────────────────────────────────────────────────────────────────────
# DISPATCH TABLE
#
# Maps cleaned trump names (without emoji prefix) to their scorer functions.
# Adding a new trump is a two-step process:
#   1. Write a _score_* function above
#   2. Add one entry here
#
# Number-card and Go-For trumps are routed separately by set membership below,
# so they don't need entries in this table.
# ──────────────────────────────────────────────────────────────────────────────

_TRUMP_SCORERS: dict = {"Perfect Draw": _score_perfect_draw, "Shield": _score_shield, "Shield+": _score_shield,
                        # same logic, different effect lambda
                        "Once-Up": _score_raise_bet, "Twice-Up": _score_raise_bet, # same logic, different effect lambda
                        "Bless": _score_bless, "Bloodshed": _score_bloodshed, "Destroy": _score_destroy,
                        "Reincarnation": _score_reincarnation, "Hush": _score_hush, "Refresh": _score_refresh,
                        "Remove": _score_remove, "Return": _score_return, "Exchange": _score_exchange,
                        "Disservice": _score_disservice, "Friendship": _score_friendship, }

# These two categories need different routing logic, so they live outside
# the main table. Membership check is O(1) with a set.
_NUMBER_CARD_NAMES: set[str] = {"2-Card", "3-Card", "4-Card", "5-Card", "6-Card", "7-Card"}
_GO_FOR_NAMES: set[str] = {"Go for 17", "Go for 24", "Go for 27"}


def evaluateTrump(trump: Trump, emotion: str) -> float:
    """
    Score a trump card from the bot's perspective given the current game state.

    The function strips the emoji prefix from the trump name before routing,
    so the scoring logic is independent of how trumps are displayed to the player.

    Returns a float score:
        0.0  = don't use
        > threshold (1.0 or 1.5 depending on bot emotion) = use it
    """
    # Gather the context values that scorers need.
    bt = cardTotal(bot)["total"]
    diff = game.state.goal - bt
    risk = botRiskScoreV2()

    # Strip the emoji prefix so lookup works regardless of display name format.
    # Format is always "EMOJI Name" e.g. "🃦 Once-Up", so we split on the
    # first space and take everything after it.
    name = trump.name.split(" ", 1)[-1] if " " in trump.name else trump.name

    # Number-card trumps use their own scorer with different parameters.
    if name in _NUMBER_CARD_NAMES:
        return _score_number_card(name, bt, diff)

    # Go-For trumps use their own scorer that only needs name and bt.
    if name in _GO_FOR_NAMES:
        return _score_go_for(name, bt)

    # All other trumps look up their scorer in the dispatch table.
    scorer = _TRUMP_SCORERS.get(name)
    if scorer:
        return scorer(bt, diff, risk, emotion, name)

    # Unknown trump — log in root mode so new trumps don't silently score 0.
    if game.root and not game.state.simulating:
        print(f"evaluateTrump: no scorer for '{name}'")
    return 0.0


# -----------------------------------------------------------------------------------------------------------------------

def simulateTrumpEffect(trump: Trump) -> None:
    """
    Applies a trump's effect in-place without the useTrump side effects
    (no stat tracking, no removal from hand, no registerGameChange).
    Used only for simulation — always call within a deep_snapshot/restore block.
    """
    trump.effect(bot)
    if trump.active:
        trump.owner = bot
        bot.active_trumps.append(trump)
        game.active_trumps.append(trump)


def comboDestroy_Up(name1: str, name2: str) -> float:
    score: float = 0.0

    # Remove the opponent's Shield/Shield+ (restoring the original bet),
    # then immediately raise the bet yourself.
    if name1 == "Destroy" and name2 in ("Once-Up", "Twice-Up"):
        if game.active_trumps:
            top_base = trumpBaseName(game.active_trumps[-1])
            if game.active_trumps[-1].owner is not bot and top_base in ("Shield", "Shield+"):
                score += 3.0  # net swing: their bet reduction is gone AND we raise it

    return score


def comboRemove_Disservice(name1: str, name2: str) -> float:
    score: float = 0.0

    # Take their best card, then force them to draw a potentially worse one.
    if name1 == "Remove" and name2 == "Disservice":
        plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
        if plyr_diff <= 4:
            score += 2.5  # double disruption is devastating when they're close

    return score


def comboUp_Bloodshed(name1: str, name2: str) -> float:
    score: float = 0.0

    # Bloodshed would destroy our own just-placed bet raise — total waste.
    if name1 in ("Once-Up", "Twice-Up") and name2 == "Bloodshed":
        score -= 4.0  # strongly discourage this order

    return score


def comboExchange_Up(name1: str, name2: str) -> float:
    score: float = 0.0

    # Take their smaller card (improving our total), then raise the bet
    # to capitalize on the improved position.
    if name1 == "Exchange" and name2 in ("Once-Up", "Twice-Up"):
        if bot.cards and plyr.cards:
            if bot.cards[-1].number > plyr.cards[-1].number:
                diff_after_swap = abs(
                    game.state.goal - (cardTotal(bot)["total"] - bot.cards[-1].number + plyr.cards[-1].number))
                plyr_diff = abs(game.state.goal - cardTotal(plyr)["visible"])
                if diff_after_swap < plyr_diff:
                    score += 2.0  # we'd be winning after the swap — raise the stakes

    return score


def comboGoFor_PerfectDraw(name1: str, name2: str) -> float:
    bt: int = cardTotal(bot)["total"]
    if name1 in _GO_FOR_NAMES and name2 == "Perfect Draw":
        new_goal = int(name1.split()[-1])
        if bt <= new_goal:
            needed = new_goal - bt
            if any(c.number == needed for c in game.available_cards):
                return 5.0
    return 0.0


def staticSynergy(t1: Trump, t2: Trump) -> float:
    """
    Hardcoded synergy bonuses for structurally known combos.
    These supplement (not replace) the dynamic measureSynergy score.
    """
    name1 = trumpBaseName(t1)
    name2 = trumpBaseName(t2)
    score = 0.0

    # ── Destroy + Once-Up/Twice-Up ───────────────────────────────────────────
    combo_destroy_up = comboDestroy_Up(name1, name2)
    score += combo_destroy_up

    # ── Anti-combo: Once-Up/Twice-Up then Bloodshed ─────────────────────────
    combo_up_bloodshed = comboUp_Bloodshed(name1, name2)
    score += combo_up_bloodshed

    # ── Remove + Disservice ──────────────────────────────
    combo_remove_disservice = comboRemove_Disservice(name1, name2)
    score += combo_remove_disservice

    # ── Exchange + Once-Up/Twice-Up ───────────────────────
    combo_exchange_up = comboExchange_Up(name1, name2)
    score += combo_exchange_up

    # ── Go For + Perfect Draw ───────────────────────
    combo_go_for_perfect_draw = comboGoFor_PerfectDraw(name1, name2)
    score += combo_go_for_perfect_draw

    return score


def evaluatePairs(individual: list[tuple[Trump, float]], emotion: str, best_score: float, best_trumps: list[Trump]) -> \
        tuple[list[Trump], float]:
    for t1, score1 in individual:
        if score1 <= 0:
            continue
        snap = game.deep_snapshot()
        game.state.simulating = True
        try:
            simulateTrumpEffect(t1)
            for t2, _ in individual:
                if t2 is t1:
                    continue
                score2_after = evaluateTrump(t2, emotion)
                synergy = staticSynergy(t1, t2)
                combo_score = score1 + score2_after * 0.8 + synergy
                if combo_score > best_score:
                    best_score = combo_score
                    best_trumps = [t1, t2]
        finally:
            game.state.simulating = False
            game.restore_snapshot(snap)  # correct: after ALL t1s have been evaluated
    return best_trumps, best_score


def remapBestTrumps(best_trumps) -> list[Trump]:
    if best_trumps:
        # After evaluatePairs, bot.trumps contains deep copies. best_trumps contains
        # original objects. Re-map by name so botChooseTrumpV3 can find them.
        current = list(bot.trumps)
        remapped: list[Trump] = []
        for bt_trump in best_trumps:
            match = next((t for t in current if t.name == bt_trump.name), None)
            if match:
                remapped.append(match)
                current.remove(match)  # prevent duplicate trump names matching twice
        best_trumps = remapped if len(remapped) == len(best_trumps) else []

    return best_trumps


def findBestCombo(emotion: str) -> tuple[list[Trump], float]:
    """
    Evaluates all ordered pairs (and singles) of trumps in the bot's hand.
    Returns the best sequence and its combined score.

    Score formula for a pair:
        combo_score = score(t1) + score(t2_after_t1) * 0.8 + static_synergy(t1, t2)

    The 0.8 discount on the second trump reflects that using two trumps
    in one turn gives the opponent information and doesn't leave resources
    for future turns.
    """
    if not bot.trumps:
        return [], 0.0

    threshold = 1.0 if bot.level < 0.5 or bot.level > 1.7 else 1.5

    # Score all individuals first (baseline)
    individual: list[tuple[Trump, float]] = [(t, evaluateTrump(t, emotion)) for t in bot.trumps]

    best_trumps: list[Trump] = []
    best_score: float = threshold  # only return something that clears the threshold

    # Single trump check
    for trump, score in individual:
        if score > best_score:
            best_score = score
            best_trumps = [trump]

    # Pair evaluation
    if len(bot.trumps) >= 2:
        best_trumps, best_score = evaluatePairs(individual, emotion, best_score, best_trumps)

    # Inside findBestCombo, after selecting the best pair:
    if game.root and len(best_trumps) == 2:
        print(f"COMBO: {trumpBaseName(best_trumps[0])} → {trumpBaseName(best_trumps[1])}")
        print(f"  Scores: t1={evaluateTrump(best_trumps[0], emotion):.2f}, "
              f"t2_after={evaluateTrump(best_trumps[1], emotion):.2f} "
              f"(estimated), static={staticSynergy(best_trumps[0], best_trumps[1]):.2f}, "
              f"total={best_score:.2f}")

    best_trumps = remapBestTrumps(best_trumps)

    return best_trumps, best_score


_GENERATIVE_TRUMPS: set[str] = {"Reincarnation", "Friendship"}
_CHAIN_THRESHOLD: float = 3.5  # conservative — chained trumps should be very good to justify immediate use


def chainTrumpsAfterGenerative(emotion: str) -> None:
    """
    After using a trump that draws new trumps (Reincarnation, Friendship),
    immediately re-evaluate the hand and use any new trump that scores
    above the chain threshold.

    This represents the bot seeing an unexpected tool and acting on it
    without hesitation — typical of Overconfident and Desperate states.
    """
    for trump in list(bot.trumps):
        score = evaluateTrump(trump, emotion)
        if score >= _CHAIN_THRESHOLD:
            if game.root:
                print(f"Chain: {trumpBaseName(trump)} scored {score:.2f}, using immediately.")
            print(f"{colored(bot.name, bot.color)} immediately plays {colored(trump.name, UNDERLINE)} (chain).")
            useTrump(trump, bot)
            return  # only chain one additional trump — avoid burning the whole hand


# -----------------------------------------------------------------------------------------------------------------------
# ---    --- --- ---

# risk level for hit
def botRiskScore() -> float:
    bot_total = cardTotal(bot)["total"]
    safe_cards: list[Card] = []
    all_cards: list[Card] = []
    for c in game.available_cards:
        all_cards.append(c)
        if c.number + bot_total <= game.state.goal:
            safe_cards.append(c)
    for c in plyr.cards:
        if c.is_hidden:  # bot doesn't know what number the hidden cards are, so they get added to total
            all_cards.append(c)
            if c.number + bot_total <= game.state.goal:
                safe_cards.append(c)

    final_score = len(safe_cards) / len(all_cards) if all_cards else 0.0

    return final_score


# risk level but a little more advanced I suppose
def botRiskScoreV2() -> float:
    bot_total: int = cardTotal(bot)["total"]
    safe: int = 0
    total: int = 0

    for c in game.available_cards:
        total += 1
        if c.number + bot_total <= game.state.goal:
            safe += 1

    for c in plyr.cards:
        if c.is_hidden:
            total += 1
            # honest estimate: use average of remaining deck
            if game.available_cards:
                avg = sum(x.number for x in game.available_cards) / len(game.available_cards)
                if avg + bot_total <= game.state.goal:
                    safe += 1

    if total == 0:
        return 0

    probability_safe: float = safe / total

    # adjust based on bet
    pressure: float = game.state.bet / 10

    final_score: float = probability_safe - pressure
    final_score = max(0.0, final_score)

    return final_score


# ---    --- --- ---

# func to guess what player is gonna do
def estimatePlayerIntent() -> float:
    diff = game.state.goal - cardTotal(plyr)["visible"]
    base = 0.1 if diff <= 2 else (0.4 if diff <= 5 else 0.8)

    # player has been hitting a lot this round, more likely to hit again
    aggression = game.state.plyr_hit_count / max(1, game.state.turn_total)
    base += aggression * 0.2

    # player passed last turn, more likely to pass again
    if game.state.plyr_last_action == "pass":
        base -= 0.2

    trump_pressure = min(len(plyr.trumps) * 0.05, 0.2)
    base += trump_pressure

    saw_pressure_on_plyr = max(0.0, 1.0 - (abs(game.state.saw - plyr.pos) / 8))
    base += saw_pressure_on_plyr * 0.15

    return max(0.0, min(1.0, base))


# ---    --- --- ---

# risk level combined with bot level
def botRiskFinal() -> bool:
    score: float = botRiskScoreV2()
    emotion: str = botSetEmotion()
    thresholds = {"Overconfident": 0.25,  # hits even in risky situations
                  "Confident": 0.45, "Neutral": 0.50, "Anxious": 0.60, "Desperate": 0.70,  # only hits when very safe
                  }
    return score > thresholds.get(emotion, 0.50)


def botLevelClamp() -> None:
    bot.level = max(0.0, min(2.0, bot.level))
    bot.target_level = max(0.0, min(2.0, bot.target_level))


# ---    --- --- ---

# set bot emotion to specific bot level
def botSetEmotion() -> str:
    if bot.level >= 1.8:
        return "Overconfident"  # takes too much risk, uses aggressive trumps recklessly
    elif bot.level >= 1.4:
        return "Confident"
    elif bot.level >= 0.8:
        return "Neutral"
    elif bot.level >= 0.4:
        return "Anxious"
    else:
        return "Desperate"  # will use any trump, takes extreme risks or extreme caution


# ---    --- --- ---

def evaluateHit() -> float:
    risk = botRiskScoreV2()
    player_pressure = estimatePlayerIntent()
    emotion = botSetEmotion()
    bot_total = cardTotal(bot)["total"]
    distance = game.state.goal - bot_total

    score = 0

    # safer = better
    score += risk * 2

    # far from goal, encourage hit
    score += distance / game.state.goal

    # if player likely to hit, we must keep up
    score += player_pressure

    saw_dist = abs(game.state.saw - bot.pos)
    if saw_dist <= 2:
        score += 1.0  # must win this round, hit more aggressively
    elif saw_dist <= 4:
        score += 0.3

    emotion_modifiers = {"Overconfident": 0.5, "Confident": 0.2, "Neutral": 0.0, "Anxious": -0.3, "Desperate": -0.5, }
    score += emotion_modifiers.get(emotion, 0.0)

    return score


def evaluatePass() -> float:
    bot_total = cardTotal(bot)["total"]
    plyr_total = cardTotal(plyr)["visible"]

    bot_diff = abs(game.state.goal - bot_total)
    plyr_diff = abs(game.state.goal - plyr_total)

    score = 0

    # winning, good reason to pass
    if bot_diff < plyr_diff:
        score += 2

    # close to goal, good to stop
    if bot_diff <= 3:
        score += 1.5

    if bot_diff > plyr_diff:
        score -= 1.5  # losing, shouldn't pass unless risk is too high

    # high bet, play safer
    score += game.state.bet / 5

    return score


def simulateHitOutcome() -> float:
    """Expected evaluatePass score if bot draws the average safe card."""
    bt = cardTotal(bot)["total"]
    safe = [c for c in game.available_cards if c.number + bt <= game.state.goal]
    BUST_PENALTY: float = -999.0
    if not safe:
        return BUST_PENALTY  # no safe cards — hitting leads to bust

    # average gain from a safe draw
    avg_gain = sum(c.number for c in safe) / len(safe)
    simulated_bt = bt + avg_gain

    # compute what evaluatePass would score with this new total
    plyr_visible = cardTotal(plyr)["visible"]
    sim_bot_diff = abs(game.state.goal - simulated_bt)
    plyr_diff = abs(game.state.goal - plyr_visible)

    future_score = 0.0
    if sim_bot_diff < plyr_diff:
        future_score += 2.0  # would be winning after the hit
    if sim_bot_diff <= 3:
        future_score += 1.5  # would be close to goal after the hit

    return future_score


def simulatePassOutcome() -> float:
    """How good is passing right now, looking one turn ahead."""
    # if we pass and opponent hits, they might get closer
    # estimate: if opponent is likely to hit, our pass advantage shrinks
    player_intent = estimatePlayerIntent()
    current_pass = evaluatePass()
    # discount current pass score by how likely player is to improve their position
    return current_pass * (1.0 - player_intent * 0.3)


# -----------------------------------------------------------------------------------------------------------------------
# -----------------------------------------------------------------------------------------------------------------------


# ! GAME LOOP
# func for game loop
def gameLoop() -> None:
    phase = Phase.ROUND_START

    while True:
        print()

        if phase == Phase.ROUND_START:
            roundStart()
            phase = Phase.PLYR_TURN

        elif phase == Phase.PLYR_TURN:
            print(f"{colored(make_possessive(plyr.name), plyr.color)} turn:")
            sleep(0.1)
            plyrTurn()
            if checkRoundEnd():
                phase = Phase.ROUND_END
            else:
                phase = Phase.BOT_TURN

        elif phase == Phase.BOT_TURN:
            print(f"{colored(make_possessive(bot.name), bot.color)} turn:")
            sleep(0.1)
            botTurn()
            if checkRoundEnd():
                phase = Phase.ROUND_END
            else:
                phase = Phase.PLYR_TURN

        elif phase == Phase.ROUND_END:
            roundEnd()
            phase = Phase.ROUND_START


# ! MAIN
if __name__ == "__main__":
    # print property
    print(colored(text=f"{PROPERTY_PROJECT_NAME} by {PROPERTY_CREATOR}", color=B_BLACK))
    print(colored(f"Inspired by {PROPERTY_INSPIRATION}, Original Link: {PROPERTY_INSPIRATION_LINK}", color=B_BLACK, ))
    print(colored(f"Copyright {PROPERTY_COPYRIGHT}", color=B_BLACK))
    print()

    main_menu()

    # ?players + game
    plyr, bot = setup_players()
    game: Game = Game(plyr, bot)

    if plyr.name == "root":  # root activation
        game.root = True
        print("Hello World!")

    # INTRO
    print()
    print(colored(f"{"*°" * 5} Twenty one. {"°*" * 5}", RED + BOLD))
    print(f"{colored(plyr.name, plyr.color)} vs. {colored(bot.name, bot.color)}")
    print()

    gameLoop()
