from time import sleep
from main import colored, BOLD, UNDERLINE, clearScreen
import pathlib


def Choice() -> None:
    print()
    print("General, Playing, Trumps, Trump List or Opponent?")
    while True:
        file_choice: str = input("> ").lower()

        if file_choice in ["general", "g", "1"]:
            file_choice = "htp_general"
            break
        elif file_choice in ["playing", "p", "2"]:
            file_choice = "htp_playing"
            break
        elif file_choice in ["trump", "t", "3"]:
            file_choice = "htp_trumps"
            break
        elif file_choice in ["list", "trump list", "l", "4"]:
            file_choice = "htp_trump_list"
            break
        elif file_choice in ["opponent", "o", "5"]:
            file_choice = "htp_opponent"
            break
        else:
            print("Invalid choice.")

    while True:
        print()
        print("What language? (EN, DE)")
        lang_choice: str = input("> ").lower()

        if not lang_choice:
            print("No input detected, defaulted to EN.")
            lang_choice = "en"
            break
        elif not (lang_choice == "en" or lang_choice == "de"):
            print("Invalid choice.")
        else:
            break

    print()
    Read(file_choice, lang_choice)


def Read(choice: str, lang: str) -> None:
    base = pathlib.Path(__file__).parent
    filename = base / "htp_files" / (choice + ".txt")
    lang = lang.upper()
    other_lang = "DE" if lang == "EN" else "EN"

    lang_reached = False

    try:
        with open(filename, encoding="utf-8") as file:
            for raw_line in file:
                line = raw_line.strip()

                # Start of desired language section
                if line == lang:
                    lang_reached = True
                    continue

                # Stop when next language section begins
                if line == other_lang and lang_reached:
                    break

                # Print lines inside the section
                if lang_reached:
                    Print(raw_line)

    except FileNotFoundError:
        print("File not found. Are the 'htp_...' files in the directory?")

    input("Press enter... ")
    clearScreen()


def Print(raw_line: str) -> None:
    line = raw_line.rstrip()
    if not line:
        print()
        return
    sleep(0.2)
    if line.startswith("@"):
        print(colored(line[1:], BOLD + UNDERLINE))
    elif line.startswith("$"):
        print(colored(line[1:], UNDERLINE))
    else:
        print(line)