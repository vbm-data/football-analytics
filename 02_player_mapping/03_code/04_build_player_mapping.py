import re
import unicodedata
from difflib import SequenceMatcher

import pandas as pd

PLAYERS1_FILE = "players1_clean.csv"
PLAYERS2_FILE = "players2_clean.csv"
OUTPUT_FILE = "player_mapping.csv"

# =========================
# TEXT CLEANSE
# =========================
# Standardise text before matching.
# This helps reduce false non-matches caused by inconsistent formatting.

def normalise_text(value):
    if pd.isna(value):
        return None

    text = str(value).strip().lower()  # set all text values to lowercase
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")  # remove accents / special characters
    text = re.sub(r"[^a-z0-9\s]", " ", text)  # remove punctuation and replace with spaces
    text = re.sub(r"\s+", " ", text).strip()  # collapse repeated spaces into a single space

    return text or None

# =========================
# FUZZY MATCH
# =========================
# Return a similarity score between two text values.
# Used only as a conservative fallback once exact matching has been attempted.

def similarity(a, b):
    if pd.isna(a) or pd.isna(b):
        return 0.0  # no score if either side is missing

    a = str(a).strip()
    b = str(b).strip()

    if not a or not b:
        return 0.0  # no score if either side is blank after trimming

    return SequenceMatcher(None, a, b).ratio()  # return score between 0 and 1

# =========================
# LOAD CLEANED INPUTS
# =========================
# Load the prepared player-level files created in earlier steps.
p1 = pd.read_csv(PLAYERS1_FILE)
p2 = pd.read_csv(PLAYERS2_FILE)

# =========================
# STANDARDISE MATCH KEYS
# =========================
# Create normalised versions of name fields for matching.
# Also create a simple DOB key so dates can be matched consistently as text.
# Convert DOB values into a consistent datetime type before matching.
# errors="coerce" turns invalid entries into nulls, rather than failing the whole script.
p1["player_name_norm"] = p1["player_name"].map(normalise_text)
p1["short_name_norm"] = p1["short_name"].map(normalise_text)
p1["date_of_birth"] = pd.to_datetime(p1["date_of_birth"], errors="coerce")
p1["dob_key"] = p1["date_of_birth"].dt.strftime("%Y-%m-%d")  # convert DOB to common YYYY-MM-DD format

p2["player_name_norm"] = p2["player_name"].map(normalise_text)
p2["nickname_norm"] = p2["nickname"].map(normalise_text)
p2["date_of_birth"] = pd.to_datetime(p2["date_of_birth"], errors="coerce")
p2["dob_key"] = p2["date_of_birth"].dt.strftime("%Y-%m-%d")  # convert DOB to common YYYY-MM-DD format

# =========================
# 1. EXACT MATCH ON tr_id
# =========================
# Merge the two datasets where both sides share the same tr_id.
# how="inner" keeps only records that exist in both datasets, this step only returns successful exact matches.
tr_matches = p1[p1["tr_id"].notna()].merge(
    p2[p2["tr_id"].notna()],
    on="tr_id",
    how="inner",
    suffixes=("_p1", "_p2")
)

tr_matches["match_method"] = "exact_tr_id"
tr_matches["confidence"] = 1.00  # maximum confidence for deterministic identifier match

# Store matched IDs in sets so they can be excluded from later matching steps.
# Makes checks more efficient by keeping later stages focused only on unmatched records.
matched_p1 = set(tr_matches["source1_id"])
matched_p2 = set(tr_matches["source2_id"])

# .isin(...) checks whether an ID is in the matched set,
# ~ reverses the check so only unmatched rows remain.
p1_remaining = p1[~p1["source1_id"].isin(matched_p1)].copy()
p2_remaining = p2[~p2["source2_id"].isin(matched_p2)].copy()

# =========================
# 2. EXACT MATCH ON NAME + DOB
# =========================
# Merge on normalised player name and date of birth.
# This is the main fallback when tr_id is missing.
# Using both fields together reduces the risk of matching players with the same name only.
name_dob_matches = p1_remaining[
    p1_remaining["player_name_norm"].notna() &
    p1_remaining["dob_key"].notna()
].merge(
    p2_remaining[
        p2_remaining["player_name_norm"].notna() &
        p2_remaining["dob_key"].notna()
    ],
    on=["player_name_norm", "dob_key"],
    how="inner",
    suffixes=("_p1", "_p2")
)

name_dob_matches["match_method"] = "exact_name_dob"
name_dob_matches["confidence"] = 0.95  # slightly lower than tr_id as this depends on source data quality

# Add the new matches to the existing matched ID sets.
# .union(...) combines both sets without creating duplicates.
matched_p1 = matched_p1.union(set(name_dob_matches["source1_id"]))
matched_p2 = matched_p2.union(set(name_dob_matches["source2_id"]))

# Reduce both datasets again so only still-unmatched records move forward.
p1_remaining = p1[~p1["source1_id"].isin(matched_p1)].copy()
p2_remaining = p2[~p2["source2_id"].isin(matched_p2)].copy()

# =========================
# 3. SHORT NAME / NICKNAME + DOB FALLBACK
# =========================
# Final conservative fallback.
# Only compare records that already share the same DOB to reduce false positives.
candidates = p1_remaining[p1_remaining["dob_key"].notna()].merge(
    p2_remaining[p2_remaining["dob_key"].notna()],
    on="dob_key",
    how="inner",
    suffixes=("_p1", "_p2")
)

# Add the new matches to the existing matched ID sets.
# .union(...) combines both sets without creating duplicates.
if len(candidates) > 0:
    candidates["name_similarity"] = candidates.apply(
        lambda r: max(
            similarity(r.get("short_name_norm"), r.get("nickname_norm")),      # short name vs nickname
            similarity(r.get("short_name_norm"), r.get("player_name_norm")),   # short name vs full player name
            similarity(r.get("player_name_norm_p1"), r.get("nickname_norm")),  # full name vs nickname
        ),
        axis=1,
    )

    # Keep only high-similarity matches.
    # The 0.90 threshold is deliberately conservative to reduce false positives.
    fuzzy_matches = candidates[candidates["name_similarity"] >= 0.90].copy()
    fuzzy_matches["match_method"] = "fuzzy_name_dob"
    fuzzy_matches["confidence"] = fuzzy_matches["name_similarity"].round(2)  # use similarity score as confidence
else:
    fuzzy_matches = pd.DataFrame()

# =========================
# STANDARDISE OUTPUT SHAPE
# =========================
# Each match stage produces slightly different merged columns.
# Convert them into one consistent output format.
# If a matching stage returns no rows, return an empty dataframe
# with the expected output structure so it can still be concatenated safely later.
def to_output(df):
    if df.empty:
        return pd.DataFrame(columns=[
            "source1_id",
            "source2_id",
            "tr_id",
            "player_name",
            "date_of_birth",
            "match_method",
            "confidence",
        ])

    out = pd.DataFrame()
    out["source1_id"] = df["source1_id"]
    out["source2_id"] = df["source2_id"]

    if "tr_id" in df.columns:
        out["tr_id"] = df["tr_id"]  # retained where available for traceability
    else:
        out["tr_id"] = None

    if "player_name_p1" in df.columns:
        out["player_name"] = df["player_name_p1"]  # use source1 name after merge if present
    else:
        out["player_name"] = df["player_name"]

    if "date_of_birth_p1" in df.columns:
        out["date_of_birth"] = df["date_of_birth_p1"]  # use source1 DOB after merge if present
    else:
        out["date_of_birth"] = df["date_of_birth"]

    out["match_method"] = df["match_method"]
    out["confidence"] = df["confidence"]

    return out

# pd.concat combines the data chunks (like UNION ALL in SQL).
# ignore_index=True resets the index
mapping = pd.concat(
    [
        to_output(tr_matches),
        to_output(name_dob_matches),
        to_output(fuzzy_matches),
    ],
    ignore_index=True,
)

# Remove duplicate mappings if the same source1/source2 pair appears more than once.
# keep="first" preserves the earliest match found, uses exact matches before lower-confidence matches.
mapping = mapping.drop_duplicates(subset=["source1_id", "source2_id"], keep="first")

# =========================
# WRITE OUTPUT
# =========================
# Write the final mapping table to CSV so it can be reviewed and submitted easily.
# index=False removes row index as an extra output column.
mapping["tr_id"] = mapping["tr_id"].astype("Int64").astype(str) # Noticed tr_id's all had .0 on the end. Formatted at this point to remove
mapping.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(mapping)} rows to {OUTPUT_FILE}")
print()
print("Match method breakdown:")
print(mapping["match_method"].value_counts(dropna=False))