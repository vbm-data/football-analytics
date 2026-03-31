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
#    Attempts to fix formatting issues
#    - lowercase
#    - remove accents
#    - remove punctuation
#    - collapse repeated spaces

def normalise_text(value):
    if pd.isna(value):
        return None

    text = str(value).strip().lower()
    text = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii")
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()

    return text or None

# =========================
# FUZZY MATCH
# =========================
# Fallback matching when 'PK' doesn't work

def similarity(a, b):
    if pd.isna(a) or pd.isna(b):
        return 0.0

    a = str(a).strip()
    b = str(b).strip()

    if not a or not b:
        return 0.0

    return SequenceMatcher(None, a, b).ratio()

# =========================
# LOAD CLEANED INPUTS
# =========================
# These files are produced by the earlier preparation scripts.
p1 = pd.read_csv(PLAYERS1_FILE)
p2 = pd.read_csv(PLAYERS2_FILE)

# Convert dates to datetime so both files use the same type for matching
p1["date_of_birth"] = pd.to_datetime(p1["date_of_birth"], errors="coerce")
p2["date_of_birth"] = pd.to_datetime(p2["date_of_birth"], errors="coerce")

# =========================
# STANDARDISE MATCH KEYS
# =========================
# Create normalised text fields to reduce false non-matches caused by
# punctuation, accents, or inconsistent casing.
p1["player_name_norm"] = p1["player_name"].map(normalise_text)
p1["short_name_norm"] = p1["short_name"].map(normalise_text)
p1["dob_key"] = p1["date_of_birth"].dt.strftime("%Y-%m-%d")

p2["player_name_norm"] = p2["player_name"].map(normalise_text)
p2["nickname_norm"] = p2["nickname"].map(normalise_text)
p2["dob_key"] = p2["date_of_birth"].dt.strftime("%Y-%m-%d")

# =========================
# 1. EXACT MATCH ON tr_id
# =========================
# This is the highest-confidence match because tr_id is the shared identifier.
tr_matches = p1[p1["tr_id"].notna()].merge(
    p2[p2["tr_id"].notna()],
    on="tr_id",
    how="inner",
    suffixes=("_p1", "_p2")
)

tr_matches["match_method"] = "exact_tr_id"
tr_matches["confidence"] = 1.00

# Remove already-matched records before moving to fallback methods.
matched_p1 = set(tr_matches["source1_id"])
matched_p2 = set(tr_matches["source2_id"])

p1_remaining = p1[~p1["source1_id"].isin(matched_p1)].copy()
p2_remaining = p2[~p2["source2_id"].isin(matched_p2)].copy()

# =========================
# 2. EXACT MATCH ON NAME + DOB
# =========================
# This is the main fallback when tr_id is missing.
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
name_dob_matches["confidence"] = 0.95

matched_p1 = matched_p1.union(set(name_dob_matches["source1_id"]))
matched_p2 = matched_p2.union(set(name_dob_matches["source2_id"]))

p1_remaining = p1[~p1["source1_id"].isin(matched_p1)].copy()
p2_remaining = p2[~p2["source2_id"].isin(matched_p2)].copy()

# =========================
# 3. SHORT NAME / NICKNAME + DOB FALLBACK
# =========================
# This is a deliberately conservative final step.
# We only compare rows that already share the same DOB.
candidates = p1_remaining[p1_remaining["dob_key"].notna()].merge(
    p2_remaining[p2_remaining["dob_key"].notna()],
    on="dob_key",
    how="inner",
    suffixes=("_p1", "_p2")
)

if len(candidates) > 0:
    candidates["name_similarity"] = candidates.apply(
        lambda r: max(
            similarity(r.get("short_name_norm"), r.get("nickname_norm")),
            similarity(r.get("short_name_norm"), r.get("player_name_norm")),
            similarity(r.get("player_name_norm_p1"), r.get("nickname_norm")),
        ),
        axis=1,
    )

    fuzzy_matches = candidates[candidates["name_similarity"] >= 0.90].copy()
    fuzzy_matches["match_method"] = "fuzzy_name_dob"
    fuzzy_matches["confidence"] = fuzzy_matches["name_similarity"].round(2)
else:
    fuzzy_matches = pd.DataFrame()

# =========================
# STANDARDISE OUTPUT SHAPE
# =========================
# Each matching stage returns slightly different columns because of merges.
# Convert them into one consistent mapping format.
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
        out["tr_id"] = df["tr_id"]
    else:
        out["tr_id"] = None

    if "player_name_p1" in df.columns:
        out["player_name"] = df["player_name_p1"]
    else:
        out["player_name"] = df["player_name"]

    if "date_of_birth_p1" in df.columns:
        out["date_of_birth"] = df["date_of_birth_p1"]
    else:
        out["date_of_birth"] = df["date_of_birth"]

    out["match_method"] = df["match_method"]
    out["confidence"] = df["confidence"]

    return out


mapping = pd.concat(
    [
        to_output(tr_matches),
        to_output(name_dob_matches),
        to_output(fuzzy_matches),
    ],
    ignore_index=True,
)

# Keep the first match found for each source1/source2 pair.
# This preserves the intended priority order of the matching steps.
mapping = mapping.drop_duplicates(subset=["source1_id", "source2_id"], keep="first")

# =========================
# WRITE OUTPUT
# =========================
mapping.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(mapping)} rows to {OUTPUT_FILE}")
print()
print("Match method breakdown:")
print(mapping["match_method"].value_counts(dropna=False))