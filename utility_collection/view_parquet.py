import polars as pl
import yaml
from pathlib import Path

# Get project root dynamically (script is in utility_collection/, so parent.parent)
project_root = Path(__file__).parent.parent

# Load config.yaml from project root / config /
config_path = project_root / 'config' / 'config.yaml'
with open(config_path, 'r') as f:
    config = yaml.safe_load(f)

# Get the data_storage_path from config (fallback to default if missing)
data_storage_path = config.get('general_settings', {}).get('data_storage_path', 'data_sto/live_feeds')

# Build the full path
base_dir = project_root / data_storage_path

# Collect all .parquet files recursively from the folder and subfolders
all_parquet_files = list(base_dir.rglob('*.parquet'))  # rglob for recursive search

if not all_parquet_files:
    raise FileNotFoundError(f"No .parquet files found in {base_dir} or its subfolders")

print(f"Found {len(all_parquet_files)} .parquet files in {base_dir} and subfolders")

# Load all files into a single DataFrame in memory (Polars auto-concats)
df = pl.read_parquet(all_parquet_files)

# Data is now in memory as df; you can use it for analysis/strategies without saving
print("Data loaded in memory. Shape:", df.shape)
print("\nSample (head 5 rows):")
print(df.head(5))

# Example in-memory processing (no file output): Compute stats
stats = df.select(
    pl.col('close').mean().alias('avg_close'),
    pl.col('volume').sum().alias('total_volume')
)
print("\nIn-memory stats:")
print(stats)