import polars as pl
import os
from pathlib import Path
import datetime
import pandas as pd

print("--- Starting Parquet Merge Utility ---")

# ============================================================
# 1️⃣ LOAD CONFIG FILE
# ============================================================
config_file_path = Path(__file__).resolve().parent.parent / 'algo_config_master.xlsx'
print(f"Loading config from: {config_file_path}")

if not config_file_path.exists():
    print(f"CRITICAL ERROR: 'algo_config_master.xlsx' not found at {config_file_path}")
    exit(1)

try:
    # Read the specific sheet into a DataFrame
    config_df = pd.read_excel(config_file_path, sheet_name='project_config', header=0)

    # Clean up the DataFrame: drop rows where 'parameter' is NaN and set it as index
    config_df = config_df.dropna(subset=['parameter'])
    config_df = config_df.set_index('parameter')

    print("Config loaded and processed successfully.")

except FileNotFoundError:
    print(f"CRITICAL ERROR: Config file not found at {config_file_path}")
    exit(1)
except ImportError:
    print("CRITICAL ERROR: 'openpyxl' is required to read .xlsx files. Please install it.")
    exit(1)
except Exception as e:
    print(f"CRITICAL ERROR: Failed to read or process 'project_config' sheet: {e}")
    exit(1)

# ============================================================
# 2️⃣ READ SETTINGS (ABSOLUTE PATHS)
# ============================================================
try:
    # Read path strings from the DataFrame's 'value' column
    merging_live_parquet_path_str = config_df.loc['merging_live_parquet_path', 'value']
    merged_parquet_path_str = config_df.loc['merged_parquet_path', 'value']

    # Convert strings to Path objects
    merging_live_parquet_path = Path(merging_live_parquet_path_str)
    merged_parquet_path = Path(merged_parquet_path_str)

    print(f"  > Source for merging: {merging_live_parquet_path}")
    print(f"  > Target for merged file: {merged_parquet_path}")

except KeyError as e:
    print(f"CRITICAL ERROR: Missing parameter {e} in 'project_config' sheet 'parameter' column.")
    exit(1)
except Exception as e:
    print(f"CRITICAL ERROR: Error reading path settings from config: {e}")
    exit(1)

# ============================================================
# 3️⃣ VERIFY SOURCE DIRECTORY
# ============================================================
search_dir = merging_live_parquet_path
if not search_dir.exists():
    print(f"Specified search directory not found: {search_dir}")
    exit(1)

# ============================================================
# 4️⃣ FIND PARQUET FILES
# ============================================================
print(f"Recursively searching for .parquet files in: {search_dir}")
split_files = list(search_dir.rglob('*.parquet'))

if not split_files:
    print(f"No .parquet files found in {search_dir} or its subfolders.")
    exit(1)

print(f"Found {len(split_files)} .parquet files to merge.")

# ============================================================
# 5️⃣ READ & MERGE FILES (schema-safe)
# ============================================================
print("Reading and merging files one by one (schema relaxed)...")
dfs = []

for f in split_files:
    try:
        tmp = pl.read_parquet(f)
        if tmp.height == 0:
            print(f"Skipping empty file: {f}")
            continue
        dfs.append(tmp)
    except Exception as e:
        print(f"⚠️ Skipping {f} due to error: {e}")

if not dfs:
    print("No valid parquet files found for merging.")
    exit(1)

df = pl.concat(dfs, how="diagonal_relaxed")
print(f"Merged total rows: {df.shape[0]} across {len(dfs)} files.")

# ============================================================
# 6️⃣ SAVE MERGED FILE
# ============================================================
merged_parquet_path.mkdir(parents=True, exist_ok=True)
current_datetime = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
source_folder_name = search_dir.name
merged_file = merged_parquet_path / f"merged_{source_folder_name}_{current_datetime}.parquet"

print(f"Writing {df.shape[0]} rows to: {merged_file}")
df.write_parquet(merged_file)

# ============================================================
# 7️⃣ CLEAN UP SPLIT FILES AND EMPTY FOLDERS
# ============================================================
print("Cleaning up split .parquet files...")
parent_dirs = set()

for file in split_files:
    try:
        parent_dirs.add(file.parent)
        os.remove(file)
    except OSError as e:
        print(f"Warning: Could not delete file {file}: {e}")

print(f"Deleted {len(split_files)} split .parquet files.")

print("Removing empty directories...")
for dir_path in sorted(list(parent_dirs), key=lambda p: len(str(p)), reverse=True):
    try:
        os.rmdir(dir_path)
        print(f"Removed empty directory: {dir_path}")
    except OSError:
        pass

print("--- Merge process finished successfully. ---")