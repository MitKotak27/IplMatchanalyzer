# IPL Match Analyzer

A menu-driven Python program that analyses past IPL matches to answer one question:
**does winning the toss help a team win the match?** It also reports team, venue and
player performance and draws three charts.

## Dataset
`matches.csv` from the *IPL Complete Dataset* on Kaggle.

- **Seasons covered:** `<fill in, e.g. 2008 - 2024>` (shown by menu option 1)
- **Rows / columns:** `<fill in>` rows, `<fill in>` columns
- **Columns used:** `season, date, team1, team2, toss_winner, toss_decision, winner, venue, player_of_match`
- `deliveries.csv` is not needed (no optional player statistics).

Download `matches.csv` and place it in the `data/` folder.

## Project structure
| File | Purpose |
|---|---|
| `main.py` | Menu loop, user input, input validation, printing |
| `analyzer.py` | `IPLAnalyzer` class: all Pandas/NumPy calculations and the report text |
| `data_utils.py` | Loading the CSV and cleaning it (user-defined module) |
| `charts.py` | Matplotlib charts (user-defined module) |
| `charts/` | Saved chart images |

## How to run
```bash
pip install -r requirements.txt
python main.py                 # uses data/matches.csv
python main.py path/to/matches.csv
```

## Data cleaning
- Removed duplicate rows and stripped extra spaces.
- **Team names:** merged renamed franchises (Delhi Daredevils -> Delhi Capitals, Kings XI Punjab -> Punjab Kings, Royal Challengers Bangalore -> Royal Challengers Bengaluru, Rising Pune Supergiants -> Rising Pune Supergiant). Old names are still accepted as input.
- **Venue names:** removed city suffixes and merged spelling variants / renamed grounds (e.g. Feroz Shah Kotla -> Arun Jaitley Stadium).
- **Season:** converted labels like `2007/08` to a single year taken from the match date.
- **Missing values:** missing `player_of_match` -> "Not awarded"; missing `city` -> "Unknown". Matches with no `winner` (abandoned / no result) are **kept** but **excluded from every win percentage**.

## Menu options
1. Dataset overview (rows, columns, data types, missing values, cleaning log)
2. Team performance (played, won, win %)
3. Toss analysis (also split by "chose to bat" / "chose to field")
4. Venue analysis (bat first vs field first wins; type `list` to see venues)
5. Top 10 Player of the Match winners
6. Head-to-head record for two teams
7. Show charts (saved to `charts/`)
8. Save report to a text file
0. Exit

Invalid menu input, unknown team/venue names, a missing data file and unwritable report paths are all handled with friendly messages.

## Charts
Run option 7, then commit the generated images in `charts/`.

### 1. Wins by each team (bar chart)
![Wins by team](charts/wins_by_team.png)

Each bar is the total matches a franchise has won (matches with no result excluded). It shows
which teams have been most successful overall. Teams with fewer seasons (e.g. Gujarat Titans, Pune
Warriors India) naturally have shorter bars, so compare this with the win % table from option 2.
`<Add 1-2 sentences about your actual result.>`

### 2. Did the toss winner win the match? (pie chart)
![Toss pie chart](charts/toss_pie.png)

Splits all decided matches into "toss winner won" and "toss winner lost". A split close to 50/50
means the toss gives almost no advantage. `<Add your actual percentage.>`

### 3. Matches played in each season (line chart)
![Matches per season](charts/matches_per_season.png)

Shows how the tournament grew over time. Jumps appear when teams were added (2011 to 10 teams,
2022 to 10 teams again after a gap) and dips when the format was shortened. `<Check against your data.>`

## Conclusion
`<Paste the "Conclusion" line from option 3 / the saved report, plus your own interpretation:>`
Toss winners won **X%** of decided matches. Because this is close to / noticeably above 50%,
the data suggests winning the toss gives `<no / a small / a clear>` advantage. Venue analysis
(option 4) shows whether chasing is favoured at specific grounds.
