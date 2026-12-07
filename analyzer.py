"""Analysis logic: the IPLAnalyzer class."""
import numpy as np
import pandas as pd


class IPLAnalyzer:
    def __init__(self, raw_df, clean_df, cleaning_log):
        self.raw = raw_df
        self.df = clean_df
        self.log = cleaning_log
        # matches that actually have a winner (used for every win %)
        self.decided = clean_df[clean_df["winner"].notna()].copy()
        self.teams = sorted(set(clean_df["team1"]) | set(clean_df["team2"]))
        self.venues = sorted(clean_df["venue"].unique())

    # ---------- helpers ----------
    @staticmethod
    def _pct(part, whole):
        return float(np.round(part / whole * 100, 2)) if whole else 0.0

    def resolve_team(self, name):
        """Case-insensitive team lookup (old names accepted). None if unknown."""
        from data_utils import clean_team
        name = clean_team(name.strip())
        for team in self.teams:
            if team.lower() == str(name).lower():
                return team
        return None

    def find_venues(self, query):
        q = query.strip().lower()
        exact = [v for v in self.venues if v.lower() == q]
        return exact or [v for v in self.venues if q and q in v.lower()]

    # ---------- 1. overview ----------
    def overview_text(self):
        lines = [f"Rows: {self.raw.shape[0]}   Columns: {self.raw.shape[1]}",
                 f"Seasons covered: {int(self.df['season'].min())} - {int(self.df['season'].max())}",
                 "", "Column names, data types and missing values (raw file):"]
        for col in self.raw.columns:
            lines.append(f"  {col:<20}{str(self.raw[col].dtype):<10}"
                         f"{int(self.raw[col].isna().sum())} missing")
        lines += ["", "First 5 rows:", self.raw.head().to_string(), "", "Cleaning steps applied:"]
        lines += [f"  - {item}" for item in self.log]
        return "\n".join(lines)

    # ---------- 2. teams ----------
    def team_performance(self):
        """List of (team, played, won, win%) tuples sorted by win %."""
        rows = []
        for team in self.teams:
            played = int(((self.decided["team1"] == team) | (self.decided["team2"] == team)).sum())
            won = int((self.decided["winner"] == team).sum())
            if played:
                rows.append((team, played, won, self._pct(won, played)))
        return sorted(rows, key=lambda r: r[3], reverse=True)

    # ---------- 3. toss ----------
    def toss_analysis(self):
        d = self.decided
        toss_won = d["toss_winner"] == d["winner"]
        total, won = len(d), int(toss_won.sum())
        result = {"total": total, "won": won, "lost": total - won,
                  "pct": self._pct(won, total)}
        for choice in ("bat", "field"):
            sub = d[d["toss_decision"] == choice]
            w = int((sub["toss_winner"] == sub["winner"]).sum())
            result[choice] = (len(sub), w, self._pct(w, len(sub)))
        return result

    # ---------- 4. venues ----------
    def _batting_first(self, frame):
        other = np.where(frame["toss_winner"] == frame["team1"], frame["team2"], frame["team1"])
        return np.where(frame["toss_decision"] == "bat", frame["toss_winner"], other)

    def venue_analysis(self, venue):
        sub = self.decided[self.decided["venue"] == venue]
        bat_first_team = self._batting_first(sub)
        bat_wins = int((sub["winner"].to_numpy() == bat_first_team).sum())
        total = len(sub)
        return {"venue": venue, "total": total,
                "bat": bat_wins, "bat_pct": self._pct(bat_wins, total),
                "field": total - bat_wins, "field_pct": self._pct(total - bat_wins, total)}

    # ---------- 5. players ----------
    def top_players(self, n=10):
        counts = self.df[self.df["player_of_match"] != "Not awarded"]["player_of_match"].value_counts()
        return list(counts.head(n).items())

    # ---------- 6. head to head ----------
    def head_to_head(self, a, b):
        pair = self.df[((self.df["team1"] == a) & (self.df["team2"] == b)) |
                       ((self.df["team1"] == b) & (self.df["team2"] == a))]
        return {"played": len(pair),
                a: int((pair["winner"] == a).sum()),
                b: int((pair["winner"] == b).sum()),
                "no_result": int(pair["winner"].isna().sum())}

    # ---------- chart data ----------
    def matches_per_season(self):
        counts = self.df.groupby("season").size()
        return counts.index.astype(int).tolist(), counts.tolist()

    # ---------- 8. report ----------
    def build_report(self):
        t = self.toss_analysis()
        out = ["===== IPL MATCH ANALYZER - SUMMARY REPORT =====",
               f"Seasons: {int(self.df['season'].min())} - {int(self.df['season'].max())}   "
               f"Matches: {len(self.df)}   With a winner: {len(self.decided)}",
               "", "TEAM PERFORMANCE", f"{'Team':<30}{'Played':>7}{'Won':>6}{'Win %':>8}"]
        out += [f"{n:<30}{p:>7}{w:>6}{pc:>8.2f}" for n, p, w, pc in self.team_performance()]
        out += ["", "TOSS ANALYSIS",
                f"Matches with a winner       : {t['total']}",
                f"Toss winner won the match   : {t['won']}",
                f"Toss winner lost the match  : {t['lost']}",
                f"Toss winner win percentage  : {t['pct']:.2f}%",
                f"Won after choosing to bat   : {t['bat'][1]}/{t['bat'][0]} ({t['bat'][2]:.2f}%)",
                f"Won after choosing to field : {t['field'][1]}/{t['field'][0]} ({t['field'][2]:.2f}%)",
                "", "TOP 10 PLAYER OF THE MATCH"]
        out += [f"{i}. {name} - {n}" for i, (name, n) in enumerate(self.top_players(), 1)]
        out += ["", "VENUES (bat first vs field first, venues with 10+ decided matches)",
                f"{'Venue':<45}{'Matches':>8}{'Bat 1st %':>10}{'Field 1st %':>12}"]
        for v in self.venues:
            r = self.venue_analysis(v)
            if r["total"] >= 10:
                out.append(f"{v:<45}{r['total']:>8}{r['bat_pct']:>10.2f}{r['field_pct']:>12.2f}")
        out += ["", "CONCLUSION", self.conclusion()]
        return "\n".join(out)

    def conclusion(self):
        t = self.toss_analysis()
        diff = abs(t["pct"] - 50)
        verdict = ("only a marginal edge" if diff < 3 else
                   "a small edge" if diff < 6 else "a noticeable edge")
        return (f"Toss winners won {t['pct']:.2f}% of {t['total']} decided matches, "
                f"which is {verdict} over a coin-flip (50%). Winning the toss helps "
                f"little on its own; team strength and conditions matter more.")
