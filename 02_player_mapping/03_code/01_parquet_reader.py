import pandas as pd

df = pd.read_parquet("players1.parquet")

print("\n=== COLUMNS ===")
print(df.columns.tolist())

print("\n=== SAMPLE DATA ===")
print(df.head(5))