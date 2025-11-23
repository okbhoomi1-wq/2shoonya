import pandas as pd

# Load the Parquet file into a Pandas DataFrame
df = pd.read_parquet(r'E:\algo_trade\data_sto\processed\merged_LiveFeed-2025-11-20_2025-11-20_13-17-33.parquet')  # Use raw string (r prefix) to handle backslashes properly

# Export the DataFrame to an Excel file
df.to_excel(r'E:\algo_trade\data_sto\ParquetExcel\merged_LiveFeed-2025-11-20_2025-11-20_13-17-33.xlsx', index=False)  # Use raw string (r prefix) to handle backslashes properly