"""IPL Match Analyzer - menu-driven entry point.

Usage:  python main.py [path/to/matches.csv]
"""
import sys

from analyzer import IPLAnalyzer
import charts
import data_utils

DEFAULT_PATH = "data/matches.csv"

MENU = """
===== IPL MATCH ANALYZER =====
1. Dataset overview
2. Team performance
3. Toss analysis
4. Venue analysis
5. Top Player of the Match winners
6. Head-to-head record
7. Show charts
8. Save report
0. Exit"""


def load_analyzer(path):
    """Keep asking until a valid file loads (or the user quits with a blank)."""
    while True:
        try:
            raw = data_utils.load_matches(path)
            clean, log = data_utils.clean_matches(raw)
            return IPLAnalyzer(raw, clean, log)
        except FileNotFoundError:
            print(f"File not found: {path}")
        except (ValueError, OSError) as err:
            print(f"Could not read file: {err}")
        path = input("Enter path to matches.csv (blank to quit): ").strip()
        if not path:
            sys.exit(0)


def ask_team(an, prompt):
    while True:
        name = input(prompt + " (blank to cancel)\n>> ")
        if not name.strip():
            return None
        team = an.resolve_team(name)
        if team:
            return team
        print("Team not found. Please try again.")


def show_teams(an):
    print("Option 2: Team performance")
    print(f"{'Team':<30}{'Played':>7}{'Won':>6}{'Win %':>8}")
    for name, played, won, pct in an.team_performance():
        print(f"{name:<30}{played:>7}{won:>6}{pct:>8.2f}")


def show_toss(an):
    t = an.toss_analysis()
    print("Option 3: Toss analysis")
    print(f"Matches with a winner       : {t['total']}")
    print(f"Toss winner won the match   : {t['won']}")
    print(f"Toss winner lost the match  : {t['lost']}")
    print(f"Toss winner win percentage  : {t['pct']:.2f}%")
    print(f"Won after choosing to bat   : {t['bat'][1]}/{t['bat'][0]} ({t['bat'][2]:.2f}%)")
    print(f"Won after choosing to field : {t['field'][1]}/{t['field'][0]} ({t['field'][2]:.2f}%)")
    print("\nConclusion:", an.conclusion())


def show_venue(an):
    print("Option 4: Venue analysis")
    while True:
        q = input("Enter venue name (or 'list' to see all venues):\n>> ").strip()
        if not q:
            return
        if q.lower() == "list":
            print("\n".join("  " + v for v in an.venues))
            continue
        found = an.find_venues(q)
        if not found:
            print("Venue not found. Please try again.")
        elif len(found) > 1:
            print("Several venues match, be more specific:")
            print("\n".join("  " + v for v in found))
        else:
            r = an.venue_analysis(found[0])
            print(f"\nVenue                  : {r['venue']}")
            print(f"Matches with a winner  : {r['total']}")
            print(f"Won batting first      : {r['bat']} ({r['bat_pct']:.2f}%)")
            print(f"Won fielding first     : {r['field']} ({r['field_pct']:.2f}%)")
            return


def show_players(an):
    print("Option 5: Top 10 Player of the Match winners")
    print(f"{'Rank':<6}{'Player':<25}{'Awards':>6}")
    for i, (name, n) in enumerate(an.top_players(), 1):
        print(f"{i:<6}{name:<25}{n:>6}")


def show_h2h(an):
    print("Option 6: Head-to-head record")
    a = ask_team(an, "Enter first team:")
    if a is None:
        return
    b = ask_team(an, "Enter second team:")
    while b is not None and a == b:
        print("Please choose two different teams.")
        b = ask_team(an, "Enter second team:")
    if b is None:
        return
    r = an.head_to_head(a, b)
    print(f"\nMatches played : {r['played']}")
    print(f"{a} won".ljust(15) + f": {r[a]}")
    print(f"{b} won".ljust(15) + f": {r[b]}")
    print(f"No result      : {r['no_result']}")


def show_charts(an):
    print("Option 7: Charts (also saved in the charts/ folder)")
    print("1. Wins by team (bar)\n2. Toss winner result (pie)\n"
          "3. Matches per season (line)\n4. All three")
    choice = input(">> ").strip()
    if choice not in ("1", "2", "3", "4"):
        print("Invalid input. Please enter a number from 1 to 4.")
        return
    paths = []
    if choice in ("1", "4"):
        paths.append(charts.wins_bar_chart(an.team_performance()))
    if choice in ("2", "4"):
        paths.append(charts.toss_pie_chart(an.toss_analysis()))
    if choice in ("3", "4"):
        paths.append(charts.season_line_chart(*an.matches_per_season()))
    print("Saved:", ", ".join(paths))


def save_report(an):
    print("Option 8: Save report")
    name = input("Enter file name:\n>> ").strip()
    if not name:
        print("File name cannot be empty.")
        return
    if "." not in name:
        name += ".txt"
    try:
        with open(name, "w", encoding="utf-8") as f:
            f.write(an.build_report())
        print(f"Report saved to {name}")
    except OSError as err:
        print(f"Could not save report: {err}")


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_PATH
    an = load_analyzer(path)
    actions = {
        1: lambda: print(an.overview_text()),
        2: lambda: show_teams(an), 3: lambda: show_toss(an),
        4: lambda: show_venue(an), 5: lambda: show_players(an),
        6: lambda: show_h2h(an), 7: lambda: show_charts(an),
        8: lambda: save_report(an),
    }
    while True:
        print(MENU)
        try:
            raw = input("Enter your choice:\n>> ").strip()
            choice = int(raw)
            if not 0 <= choice <= 8:
                raise ValueError
        except ValueError:
            print("Invalid input. Please enter a number from 0 to 8.")
            continue
        except (EOFError, KeyboardInterrupt):
            choice = 0
        if choice == 0:
            print("Thank you for using IPL Match Analyzer.")
            break
        actions[choice]()


if __name__ == "__main__":
    main()
