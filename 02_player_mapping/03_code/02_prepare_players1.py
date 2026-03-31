import pandas as pd

# Input and output file paths
INPUT_FILE = "players1.parquet"
OUTPUT_FILE = "players1_clean.csv"

# Load parquet file into dataframe
df = pd.read_parquet(INPUT_FILE)

# =========================
# COLUMN MAPPING
# =========================
# From the parquet read we know the exact columns
# ['id', 'first_name', 'last_name', 'short_name', 'birthday', 'gender', 'tr_id']
# Direct mapping rather than dynamic is fine for now

out = pd.DataFrame()

# Unique identifier from source system
out["source1_id"] = df["id"]

# Columns
out["first_name"] = df["first_name"]
out["last_name"] = df["last_name"]
out["short_name"] = df["short_name"]

# Convert birthday to datetime
# errors="coerce" sets invalid values NaT rather than breaking the script run
out["date_of_birth"] = pd.to_datetime(df["birthday"], errors="coerce")

# 'Primary Key'
out["tr_id"] = df["tr_id"]

# =========================
# DERIVED FIELDS
# =========================
# Create a full name field for matching against players2
out["player_name"] = (
    out["first_name"].fillna("").astype(str).str.strip() + " " +
    out["last_name"].fillna("").astype(str).str.strip()
).str.strip()

# =========================
# OUTPUT
# =========================
# Write cleaned dataset to CSV for downstream matching step
out.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(out)} rows to {OUTPUT_FILE}")