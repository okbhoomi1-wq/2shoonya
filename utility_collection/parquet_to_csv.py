import pandas as pd

# Fixed path using raw string (r'...')
file_path = r'E:\algo_trade\data_sto\live_feeds\LiveFeed-2025-11-21\RELIANCE-EQ.parquet'

# Load Parquet
df = pd.read_parquet(file_path)

# Save to Excel (openable in Excel)
df.to_excel(r'E:\algo_trade\data_sto\ParquetExcel\RELIANCE-EQ.xlsx', index=False)
print("✅ Conversion complete! Check 'NIFTY25NOV25C26100.xlsx'")

# Optional: Print first 10 rows as CSV text for quick preview
print("\nFirst 10 rows (CSV preview):")
print(df.head(10).to_csv(index=False))