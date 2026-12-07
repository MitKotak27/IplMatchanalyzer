"""Matplotlib charts. Each function saves a PNG and optionally shows it."""
import os
import matplotlib.pyplot as plt

CHART_DIR = "charts"


def _finish(fig, filename, show):
    os.makedirs(CHART_DIR, exist_ok=True)
    path = os.path.join(CHART_DIR, filename)
    fig.tight_layout()
    fig.savefig(path, dpi=150)
    if show:
        plt.show()
    plt.close(fig)
    return path


def wins_bar_chart(team_rows, show=True):
    teams = [r[0] for r in team_rows]
    wins = [r[2] for r in team_rows]
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.bar(teams, wins, color="#1f77b4")
    ax.set_title("Total Wins by Each IPL Team")
    ax.set_xlabel("Team")
    ax.set_ylabel("Matches won")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    return _finish(fig, "wins_by_team.png", show)


def toss_pie_chart(toss, show=True):
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.pie([toss["won"], toss["lost"]],
           labels=["Toss winner won", "Toss winner lost"],
           autopct="%1.1f%%", startangle=90, colors=["#2ca02c", "#d62728"])
    ax.set_title("Did the Toss Winner Win the Match?")
    return _finish(fig, "toss_pie.png", show)


def season_line_chart(seasons, counts, show=True):
    fig, ax = plt.subplots(figsize=(10, 5))
    ax.plot(seasons, counts, marker="o", color="#ff7f0e")
    ax.set_title("Matches Played in Each IPL Season")
    ax.set_xlabel("Season")
    ax.set_ylabel("Matches played")
    ax.set_xticks(seasons)
    plt.setp(ax.get_xticklabels(), rotation=45)
    ax.grid(alpha=0.3)
    return _finish(fig, "matches_per_season.png", show)
