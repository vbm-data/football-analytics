import pandas as pd

# Input and output file paths
INPUT_FILE = "players1.parquet"
OUTPUT_FILE = "players1_clean.csv"

# Load the source parquet file into a dataframe
df = pd.read_parquet(INPUT_FILE)

# =========================
# COLUMN MAPPING
# =========================
# From the file review we know the exact columns:
# ['id', 'first_name', 'last_name', 'short_name', 'birthday', 'gender', 'tr_id']
# Direct mapping is simpler than building dynamic logic and is sufficient for the task

out = pd.DataFrame()

# Source system player identifier
out["source1_id"] = df["id"]

# Copy the player name fields into the cleaned output
out["first_name"] = df["first_name"]
out["last_name"] = df["last_name"]
out["short_name"] = df["short_name"]

# Convert birthday into a consistent datetime type.
# errors="coerce" turns invalid values into nulls rather than breaking the script.
out["date_of_birth"] = pd.to_datetime(df["birthday"], errors="coerce")

# Shared identifier used for the highest-confidence match in the final mapping step
out["tr_id"] = df["tr_id"]

# =========================
# DERIVED FIELDS
# =========================
# Build a full player_name field by combining first and last name.
# fillna("") avoids null values breaking the join, and strip() removes extra spaces.
out["player_name"] = (
    out["first_name"].fillna("").astype(str).str.strip() + " " +
    out["last_name"].fillna("").astype(str).str.strip()
).str.strip()

# =========================
# OUTPUT
# =========================
# Write the cleaned player-level dataset to CSV for use in the mapping step.
# index=False removes row index from the output file.
out.to_csv(OUTPUT_FILE, index=False)

print(f"Wrote {len(out)} rows to {OUTPUT_FILE}")