import pandas as pd

INPUT_FILE = "players2.csv"
OUTPUT_FILE = "players2_clean.csv"

# Load source file into dataframe
df = pd.read_csv(INPUT_FILE)

# =========================
# COLUMN MAPPING
# =========================
# The dataset contains duplicate columns in different naming formats.
# Based on profiling, the kebab-case fields (e.g. player-name) are more consistently populated,
# so these are selected for the cleaned output.

out = pd.DataFrame()

# Source system player identifier
out["source2_id"] = df["offline-player-id"]

# Core player identity fields used in matching
out["player_name"] = df["player-name"]
out["nickname"] = df["player-nickname"]

# Convert date of birth into a consistent datetime type
# errors="coerce" turns invalid values into nulls rather than breaking the script
out["date_of_birth"] = pd.to_datetime(df["player-birth-date"], errors="coerce")

# Shared identifier used for highest-confidence matching step
out["tr_id"] = df["tr_id"]

# Contextual fields retained for potential fallback logic or manual review
out["team_name"] = df["team-name"]
out["competition_name"] = df["competition-name"]
out["season_name"] = df["season-name"]

# =========================
# DEDUPLICATION TO PLAYER GRAIN
# =========================
# players2 contains multiple rows per player across matches, seasons, and competitions.
# Reduce the dataset to one row per player before matching.

# Create a simple completeness score based on populated fields.
# This is used to prioritise rows with the most usable information.
out["completeness_score"] = (
    out["player_name"].notna().astype(int) +
    out["nickname"].notna().astype(int) +
    out["date_of_birth"].notna().astype(int) +
    out["team_name"].notna().astype(int) +
    out["competition_name"].notna().astype(int) +
    out["season_name"].notna().astype(int)
)

# Sort so the most complete record for each player appears first
out = out.sort_values(
    ["source2_id", "completeness_score"],
    ascending=[True, False]
)

# Drop duplicates to keep a single row per player
# keep="first" retains the most complete record based on the sort above
out = out.drop_duplicates(subset=["source2_id"], keep="first")

# Remove the helper column after deduplication
out = out.drop(columns=["completeness_score"])

# =========================
# OUTPUT
# =========================
# Write the cleaned player-level dataset to CSV for use in the mapping step
# index=False removes row index from the output file
out.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(out)} rows to {OUTPUT_FILE}")