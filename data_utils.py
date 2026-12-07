"""Data loading and cleaning helpers for the IPL Match Analyzer."""
import pandas as pd

REQUIRED_COLUMNS = ("team1", "team2", "toss_winner", "toss_decision",
                    "winner", "venue", "player_of_match", "season")

# Franchise renames / spelling variants -> one consistent name
TEAM_ALIASES = {
    "delhi daredevils": "Delhi Capitals",
    "kings xi punjab": "Punjab Kings",
    "royal challengers bangalore": "Royal Challengers Bengaluru",
    "rising pune supergiants": "Rising Pune Supergiant",
    "pune warriors": "Pune Warriors India",
}

# Same ground written differently / renamed (keys: lower case, no dots, no city)
VENUE_ALIASES = {
    "feroz shah kotla": "Arun Jaitley Stadium",
    "punjab cricket association is bindra stadium": "Punjab Cricket Association Stadium",
    "punjab cricket association stadium": "Punjab Cricket Association Stadium",
    "rajiv gandhi international cricket stadium": "Rajiv Gandhi International Stadium",
    "rajiv gandhi intl cricket stadium": "Rajiv Gandhi International Stadium",
    "zayed cricket stadium": "Sheikh Zayed Stadium",
    "subrata roy sahara stadium": "Maharashtra Cricket Association Stadium",
    "sardar patel stadium": "Narendra Modi Stadium",
    "ma chidambaram stadium": "MA Chidambaram Stadium",
    "m chinnaswamy stadium": "M Chinnaswamy Stadium",
}


def load_matches(path):
    """Read matches.csv. Raises FileNotFoundError / ValueError for bad input."""
    try:
        df = pd.read_csv(path)
    except pd.errors.EmptyDataError:
        raise ValueError("The file is empty.")
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError("Missing required column(s): " + ", ".join(missing))
    return df


def clean_team(name):
    if pd.isna(name):
        return name
    name = " ".join(str(name).split())
    return TEAM_ALIASES.get(name.lower(), name)


def clean_venue(name):
    if pd.isna(name):
        return "Unknown"
    stadium = str(name).split(",")[0].replace(".", " ")
    stadium = " ".join(stadium.split())
    return VENUE_ALIASES.get(stadium.lower(), stadium)


def clean_season(row):
    """Season = calendar year of the match (handles '2007/08' style labels)."""
    date = pd.to_datetime(row.get("date"), errors="coerce")
    if pd.notna(date):
        return int(date.year)
    digits = str(row["season"])[:4]
    return int(digits) if digits.isdigit() else pd.NA


def clean_matches(df):
    """Return (clean_df, log) where log is a list of what was changed."""
    df = df.copy()
    log = []

    before = len(df)
    df = df.drop_duplicates(subset="id") if "id" in df.columns else df.drop_duplicates()
    if len(df) < before:
        log.append(f"Removed {before - len(df)} duplicate rows")

    for col in df.select_dtypes(include="object").columns:
        df[col] = df[col].str.strip()

    for col in ("team1", "team2", "toss_winner", "winner"):
        changed = (df[col].map(clean_team) != df[col]).sum()
        df[col] = df[col].map(clean_team)
        if changed:
            log.append(f"Standardised {changed} team names in '{col}'")

    df["venue"] = df["venue"].map(clean_venue)
    log.append("Standardised venue names (removed city suffixes, merged renamed grounds)")

    df["toss_decision"] = df["toss_decision"].str.lower()
    df["season"] = df.apply(clean_season, axis=1)
    log.append("Converted season to a single year (from match date)")

    n_pom = df["player_of_match"].isna().sum()
    df["player_of_match"] = df["player_of_match"].fillna("Not awarded")
    if "city" in df.columns:
        df["city"] = df["city"].fillna("Unknown")
    log.append(f"Filled {n_pom} missing player_of_match with 'Not awarded'")

    n_nw = df["winner"].isna().sum()
    log.append(f"Kept {n_nw} no-result matches (winner empty); excluded from win %")
    return df.reset_index(drop=True), log
