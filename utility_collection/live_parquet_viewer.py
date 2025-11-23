import polars as pl
from pathlib import Path
import time
import os

# Import the config loader from your project
from config_loader import load_config

# Simple ASCII line chart function (no extra libs; scales data to console height)
def ascii_line_chart(data, height=10, width=50):
    if not data:
        return "No data for chart"
    min_val, max_val = min(data), max(data)
    range_val = max_val - min_val if max_val > min_val else 1
    chart = []
    for y in range(height, -1, -1):
        line = [' '] * (width + 1)
        line[0] = '|'
        for x in range(1, width + 1):
            idx = int((len(data) - 1) * (x - 1) / width)
            val = (data[idx] - min_val) / range_val
            if int(val * height) == y:
                line[x] = '*'
        chart.append(''.join(line))
    chart.append('-' * (width + 1))
    return '\n'.join(chart)


# Get project root dynamically
project_root = Path(__file__).parent.parent

# Load the Excel config using your project's load_config
project_cfg = load_config(sheet_name="project_config")

# Get the data_storage_path from Excel (fallback to default)
data_storage_path_row = project_cfg[project_cfg['parameter'] == 'data_storage_path']
data_storage_path = data_storage_path_row['value'].values[0] if not data_storage_path_row.empty else 'data_sto/live_feeds'

# Build the full path
base_dir = project_root / data_storage_path

# In-memory DataFrame (starts empty; appends new data live)
live_df = pl.DataFrame()

# Poll interval (seconds; control from here or add to config later)
poll_interval = 5

print(f"Monitoring Parquet files in {base_dir} and subfolders. Updating every {poll_interval}s...")
print("Press Ctrl+C to stop.")

try:
    while True:
        # Find all current .parquet files recursively
        all_parquet_files = list(base_dir.rglob('*.parquet'))

        if all_parquet_files:
            # Load each file individually and concat with diagonal_relaxed to handle missing columns
            dfs = [pl.read_parquet(f) for f in all_parquet_files]
            new_df = pl.concat(dfs, how='diagonal_relaxed')  # Fills missing columns with nulls

            # Append to live_df (in memory; dedup by ts_epoch if needed)
            if not live_df.is_empty():
                live_df = live_df.vstack(new_df.filter(pl.col('ts_epoch') > live_df['ts_epoch'].max()))
            else:
                live_df = new_df

            # Display updates
            os.system('cls' if os.name == 'nt' else 'clear')  # Clear console for "live" feel
            print(f"Live Data Shape: {live_df.shape}")
            print("\nLatest 5 Rows:")
            print(live_df.tail(5))

            # Example in-memory query/processing (no files): Group by symbol, avg close
            summary = live_df.group_by('base_symbol').agg(
                pl.col('close').mean().alias('avg_close'),
                pl.col('volume').sum().alias('total_volume')
            )
            print("\nLive Summary by Symbol:")
            print(summary)

            # Simple ASCII chart of close prices (last 50 points; in memory)
            recent_closes = live_df.select('close').tail(50).to_series().to_list()
            print("\nASCII Chart of Recent Close Prices:")
            print(ascii_line_chart(recent_closes))

        time.sleep(poll_interval)
except KeyboardInterrupt:
    print("\nStopped monitoring. Final data remains in memory for further use.")
    # Here, live_df is available; e.g., for strategy: live_df.filter(...).with_columns(...)