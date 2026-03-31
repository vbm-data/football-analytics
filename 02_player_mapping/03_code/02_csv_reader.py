import pandas as pd

df = pd.read_csv("players2.csv", low_memory=False)

print("\n=== COLUMNS ===")
print(df.columns.tolist())

print("\n=== SAMPLE DATA ===")
print(df.head(5))