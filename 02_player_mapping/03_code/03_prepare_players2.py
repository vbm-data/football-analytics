import pandas as pd

INPUT_FILE = "players2.csv"
OUTPUT_FILE = "players2_clean.csv"

# Load source file
# low_memory=False reduced warnings
df = pd.read_csv(INPUT_FILE, low_memory=False)

# =========================
# COLUMN MAPPING
# =========================
# The file contains duplicate field sets in different case format.
# For this solution, use the 'player-level' fields consistently, as they are more populated.

out = pd.DataFrame()

# Source system player identifier
out["source2_id"] = df["offline-player-id"]

# Player identity fields
out["player_name"] = df["player-name"]
out["nickname"] = df["player-nickname"]
out["date_of_birth"] = pd.to_datetime(df["player-birth-date"], errors="coerce")
out["tr_id"] = df["tr_id"]

# Contextual fields retained
out["team_name"] = df["team-name"]
out["competition_name"] = df["competition-name"]
out["season_name"] = df["season-name"]

# =========================
# DEDUPLICATION TO PLAYER GRAIN
# =========================
# players2 contains multiple rows per player across seasons / competitions.
# Reduce it to one preferred row per player before matching.
#
# Preference rule:
# keep the row with the greatest number of populated useful fields

out["completeness_score"] = (
    out["player_name"].notna().astype(int) +
    out["nickname"].notna().astype(int) +
    out["date_of_birth"].notna().astype(int) +
    out["team_name"].notna().astype(int) +
    out["competition_name"].notna().astype(int) +
    out["season_name"].notna().astype(int)
)

out = out.sort_values(
    ["source2_id", "completeness_score"],
    ascending=[True, False]
)

out = out.drop_duplicates(subset=["source2_id"], keep="first")
out = out.drop(columns=["completeness_score"])

# =========================
# OUTPUT
# =========================
# Write cleaned player-level dataset for downstream matching
out.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(out)} rows to {OUTPUT_FILE}")