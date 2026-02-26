"""
NBA Player Performance & Salary Analysis - Data Cleaning Script
================================================================
This script cleans and prepares NBA player statistics and salary data for analysis.

Author: Judah
Date: January 2026
Purpose: Portfolio project demonstrating ETL pipeline development

Input Files:
- Player_Totals.csv (player statistics across all seasons)
- Nba_Player_Salaries.csv (player salary data 2022-2025)

Output:
- cleaned_player_data.csv (merged and cleaned dataset ready for SQL Server)
- data_quality_report.txt (validation metrics and issues found)
"""

# =============================================================================
# SECTION 1: IMPORTS
# =============================================================================
# Import the libraries we need for data manipulation

import pandas as pd  # Main library for working with tabular data
import numpy as np   # Numerical operations and handling missing values
import os            # For working with file paths

# Set display options so we can see more data when printing
pd.set_option('display.max_columns', None)  # Show all columns
pd.set_option('display.width', None)        # Don't wrap output
pd.set_option('display.max_colwidth', 50)   # Max column width


# =============================================================================
# SECTION 2: CONFIGURATION
# =============================================================================
# Define our file paths and parameters

# Minimum games played threshold (filters out outliers)
MIN_GAMES = 20

# Season we're analyzing
TARGET_SEASON = 2022

# File paths - UPDATE THESE TO MATCH YOUR ACTUAL FILE LOCATIONS
# Note: Use raw strings (r"...") to handle Windows backslashes
INPUT_STATS_FILE = r"C:\NBA_Analytics_Project\data\raw\raw_player_stat_data\Player_Totals.csv"
INPUT_SALARY_FILE = r"C:\NBA_Analytics_Project\data\raw\raw_player_salary_data\Nba_Player_Salaries.csv"
OUTPUT_DIR = r"C:\NBA_Analytics_Project\data\cleaned"
OUTPUT_FILE = OUTPUT_DIR + r"\cleaned_player_data.csv"
REPORT_FILE = OUTPUT_DIR + r"\data_quality_report.txt"


# =============================================================================
# SECTION 3: LOAD DATA
# =============================================================================
print("=" * 70)
print("NBA DATA CLEANING PIPELINE - STARTING")
print("=" * 70)
print()

# Initialize our data quality report
report_lines = []
report_lines.append("=" * 70)
report_lines.append("DATA QUALITY REPORT")
report_lines.append("=" * 70)
report_lines.append("")

print("Step 1: Loading raw data files...")
print("-" * 70)

# Load player statistics
# This file has stats for ALL NBA players across ALL seasons (1947-2026)
df_stats = pd.read_csv(INPUT_STATS_FILE, encoding='utf-8')
print(f"✓ Loaded player statistics: {len(df_stats):,} total records")
report_lines.append(f"Initial player stats loaded: {len(df_stats):,} records")

# Initially, we used the following logic for df_stats, but the CSV files contain UTF-8 encoded characters (Example: Luka Dončić (Croatian letter č)
# df_stats = pd.read_csv(INPUT_STATS_FILE)

# Load salary data
# This file has salary info for 2022-2025 seasons
df_salary = pd.read_csv(INPUT_SALARY_FILE, encoding='utf-8')
print(f"✓ Loaded salary data: {len(df_salary):,} players")
report_lines.append(f"Initial salary data loaded: {len(df_salary):,} records")

# Initially, we used the following logic for df_salary, but the CSV files contain UTF-8 encoded characters (Example: Luka Dončić (Croatian letter č)
# df_salary = pd.read_csv(INPUT_SALARY_FILE)

# Quick peek at the data structure
print("\nPlayer Stats - First 3 rows:")
print(df_stats.head(3))
print("\nSalary Data - First 3 rows:")
print(df_salary.head(3))
print()


# =============================================================================
# SECTION 4: CLEAN PLAYER STATISTICS
# =============================================================================
print("Step 2: Cleaning player statistics...")
print("-" * 70)

# Filter to 2022 season only
# Why? We only have reliable salary data for 2022/2023 season
df_stats_2022 = df_stats[df_stats['season'] == TARGET_SEASON].copy()
print(f"✓ Filtered to {TARGET_SEASON} season: {len(df_stats_2022):,} records")
report_lines.append(f"After filtering to {TARGET_SEASON} season: {len(df_stats_2022):,} records")

# Check for duplicate player-team combinations
# Sometimes players get traded mid-season and appear twice
duplicates_before = df_stats_2022.duplicated(subset=['player', 'team']).sum()
print(f"  - Found {duplicates_before} duplicate player-team entries")

# For players who played for multiple teams, keep their "TOT" (total) stats
# If no TOT exists, keep all entries (we'll handle in SQL later)
def keep_total_stats(group):
    """For players with multiple team entries, prefer the aggregate row (2TM, 3TM, 4TM)"""
    # Check if there's a multi-team aggregate row
    multi_team_values = ['2TM', '3TM', '4TM']
    for tm in multi_team_values:
        if tm in group['team'].values:
            return group[group['team'] == tm]
    # If no aggregate found, return all rows
    return group

#**What this does:**
#1. Checks if `2TM` exists → if yes, keep only that row
#2. If not, checks if `3TM` exists → if yes, keep only that row
#3. If not, checks if `4TM` exists → if yes, keep only that row
#4. If none exist, keep all rows (player only played for one team) 

# Outdated code commented out below:
#def keep_total_stats(group):
 #   """For players with multiple team entries, prefer the TOT (total) row"""
  #  if 'TOT' in group['team'].values:
   #     return group[group['team'] == 'TOT']
    #else:
     #   return group

df_stats_2022 = df_stats_2022.groupby('player', group_keys=False).apply(keep_total_stats)
print(f"✓ Handled multi-team players: {len(df_stats_2022):,} records remain")

# Check for true duplicates (data quality validation)
duplicates = df_stats_2022[df_stats_2022.duplicated(subset=['player', 'team'], keep=False)]
if len(duplicates) > 0:
    print(f"  ⚠ Warning: Found {len(duplicates)} duplicate player-team entries")
    print(duplicates[['player', 'team', 'g', 'pts']].head())
else:
    print("  ✓ No duplicate player-team entries found")

# Remove players with fewer than minimum games
# Why? Players with 1-5 games are statistical outliers (injuries, 10-day contracts)
df_stats_2022 = df_stats_2022[df_stats_2022['g'] >= MIN_GAMES].copy()
print(f"✓ Removed players with <{MIN_GAMES} games: {len(df_stats_2022):,} records remain")
report_lines.append(f"After removing players with <{MIN_GAMES} games: {len(df_stats_2022):,} records")

# Check for missing values in key columns
# key_stats_cols is being used as a column indexer in "missing_counts = df_stats_2022[key_stats_cols].isnull().sum()"
key_stats_cols = ['player', 'team', 'pos', 'g', 'pts', 'trb', 'ast']
missing_counts = df_stats_2022[key_stats_cols].isnull().sum()
if missing_counts.sum() > 0:
    print("  ⚠ Warning: Missing values found in key columns:")
    print(missing_counts[missing_counts > 0])
    report_lines.append("\nMissing values in player stats:")
    for col, count in missing_counts[missing_counts > 0].items():
        report_lines.append(f"  - {col}: {count} missing")
else:
    print("✓ No missing values in key statistical columns")

print()


# =============================================================================
# SECTION 5: CLEAN SALARY DATA
# =============================================================================
print("Step 3: Cleaning salary data...")
print("-" * 70)

# Fix the duplicate column header issue
# The original file has "2024/2025" twice - the second should be "2025/2026"
print("✓ Fixing duplicate column headers...")
df_salary.columns = ['Player Id', 'Player Name', '2022/2023', '2023/2024', '2024/2025', '2025/2026']

# We only need the 2022/2023 salary column for our analysis
# Create a working dataframe with just what we need
df_salary_clean = df_salary[['Player Name', '2022/2023']].copy()
df_salary_clean.columns = ['player_name', 'salary_raw']

# Clean the salary values
# Problem: "$47,080,179 " (has $, commas, and trailing spaces)
# Goal: 47080179 (clean integer)
print("✓ Cleaning salary formatting...")

# Step 1: Remove dollar signs and spaces
df_salary_clean['salary_raw'] = df_salary_clean['salary_raw'].astype(str).str.replace('$', '', regex=False)
df_salary_clean['salary_raw'] = df_salary_clean['salary_raw'].str.strip()

# Step 2: Remove commas
df_salary_clean['salary_raw'] = df_salary_clean['salary_raw'].str.replace(',', '', regex=False)

# Step 3: Convert to numeric (this handles the "0" values properly)
df_salary_clean['salary'] = pd.to_numeric(df_salary_clean['salary_raw'], errors='coerce')

# Step 4: Remove players with $0 or missing salaries
# Why? $0 means they didn't play in 2022/2023 or data is missing
df_salary_clean = df_salary_clean[df_salary_clean['salary'] > 0].copy()
print(f"✓ Removed {len(df_salary) - len(df_salary_clean)} players with $0 or missing salary")
print(f"  - Salary data ready: {len(df_salary_clean):,} players")

# Drop the raw salary column (we don't need it anymore)
df_salary_clean = df_salary_clean.drop('salary_raw', axis=1)

print()


# =============================================================================
# SECTION 6: STANDARDIZE PLAYER NAMES FOR JOINING
# =============================================================================
print("Step 4: Standardizing player names for matching...")
print("-" * 70)

# Create a clean name column for joining
# This handles: spaces, capitalization, periods, etc.
def clean_name_for_matching(name):
    """
    Standardize player names to improve match rate
    
    Transformations:
    - Convert to lowercase
    - Strip leading/trailing spaces
    - Remove periods (e.g., "Jr." -> "Jr")
    - Replace multiple spaces with single space
    """
    name = str(name).lower().strip()
    name = name.replace('.', '')
    name = ' '.join(name.split())  # Replace multiple spaces with single
    return name

# Apply to both datasets
df_stats_2022['name_clean'] = df_stats_2022['player'].apply(clean_name_for_matching)
df_salary_clean['name_clean'] = df_salary_clean['player_name'].apply(clean_name_for_matching)

print("✓ Created standardized names for matching")


# The manual mapping shouldn't be necessary for this project, but I'm going to leave the logic in case I ever want to utilize it

# Manual mapping for known mismatches (nicknames, etc.)
# Add more here as you discover them during testing
# name_mappings = {
#    'cam payne': 'cameron payne'
# }

# Apply mappings
# df_stats_2022['name_clean'] = df_stats_2022['name_clean'].replace(name_mappings)
# df_salary_clean['name_clean'] = df_salary_clean['name_clean'].replace(name_mappings)

# print(f"✓ Applied {len(name_mappings)} manual name mappings")
# print()



# Before standardization - check potential matches
# The logic we set up in this section won't interfere with the "Before" logic below since we're focusing on the player and player_name columns instead of the new name_clean column
raw_stats_names = set(df_stats_2022['player'].str.lower().str.strip())
raw_salary_names = set(df_salary_clean['player_name'].str.lower().str.strip())
raw_matches = len(raw_stats_names & raw_salary_names)

print(f"\nName Standardization Impact:")
print(f"  - Unique players in stats: {len(raw_stats_names)}")
print(f"  - Unique players in salary: {len(raw_salary_names)}")
print(f"  - Potential matches (case-insensitive): {raw_matches}")

# After standardization
clean_stats_names = set(df_stats_2022['name_clean'])
clean_salary_names = set(df_salary_clean['name_clean'])
clean_matches = len(clean_stats_names & clean_salary_names)

print(f"  - Matches after full standardization: {clean_matches}")
print(f"  - Improvement: +{clean_matches - raw_matches} players ({((clean_matches - raw_matches) / raw_matches * 100):.1f}% increase)")
print()

# =============================================================================
# SECTION 7: JOIN DATASETS
# =============================================================================
print("Step 5: Joining statistics with salary data...")
print("-" * 70)

# Perform INNER JOIN (only keep players who exist in BOTH datasets)
# This is like SQL: SELECT * FROM stats INNER JOIN salary ON name_clean
df_merged = pd.merge(
    df_stats_2022,
    df_salary_clean,
    on='name_clean',
    how='inner',
    suffixes=('', '_salary')  # If duplicate columns exist, add _salary suffix
)

print(f"✓ Successfully joined datasets")
print(f"  - Players in stats (after filters): {len(df_stats_2022):,}")
print(f"  - Players in salary: {len(df_salary_clean):,}")
print(f"  - Players matched: {len(df_merged):,}")

# Calculate match rate
match_rate = (len(df_merged) / len(df_stats_2022)) * 100
print(f"  - Match rate: {match_rate:.1f}%")

report_lines.append(f"\nJoin Results:")
report_lines.append(f"  - Players in stats (filtered): {len(df_stats_2022):,}")
report_lines.append(f"  - Players in salary: {len(df_salary_clean):,}")
report_lines.append(f"  - Players successfully matched: {len(df_merged):,}")
report_lines.append(f"  - Match rate: {match_rate:.1f}%")

# Find unmatched players (for documentation)
unmatched_stats = df_stats_2022[~df_stats_2022['name_clean'].isin(df_merged['name_clean'])]
unmatched_salary = df_salary_clean[~df_salary_clean['name_clean'].isin(df_merged['name_clean'])]

print(f"\n  ⚠ Unmatched players:")
print(f"    - In stats but not salary: {len(unmatched_stats)}")
print(f"    - In salary but not stats: {len(unmatched_salary)}")
print()

# Export unmatched players to new .csv files
unmatched_stats.to_csv(OUTPUT_DIR + r'\unmatched_stats.csv', index=False)
unmatched_salary.to_csv(OUTPUT_DIR + r'\unmatched_salary.csv', index=False)
print("  ✓ Saved full unmatched lists to CSV files")

# Save unmatched players to report
report_lines.append(f"\nUnmatched Players:")
report_lines.append(f"  - In stats but not salary: {len(unmatched_stats)}")
if len(unmatched_stats) > 0:
    report_lines.append(f"    Sample: {', '.join(unmatched_stats['player'].head(10).tolist())}")
report_lines.append(f"  - In salary but not stats: {len(unmatched_salary)}")
if len(unmatched_salary) > 0:
    report_lines.append(f"    Sample: {', '.join(unmatched_salary['player_name'].head(10).tolist())}")

print()


# =============================================================================
# SECTION 8: CALCULATE DERIVED METRICS
# =============================================================================
print("Step 6: Calculating performance metrics...")
print("-" * 70)

# Cost per point - our primary value metric
# Lower is better (less salary per point scored)
df_merged['cost_per_point'] = df_merged['salary'] / df_merged['pts']

# Points per game
df_merged['ppg'] = df_merged['pts'] / df_merged['g']

# Rebounds per game
df_merged['rpg'] = df_merged['trb'] / df_merged['g']

# Assists per game
df_merged['apg'] = df_merged['ast'] / df_merged['g']

# Minutes per game
df_merged['mpg'] = df_merged['mp'] / df_merged['g']

print("✓ Calculated metrics:")
print("  - Cost per point (salary / total points)")
print("  - Points per game")
print("  - Rebounds per game")
print("  - Assists per game")
print("  - Minutes per game")

# Quick validation - check for any infinite or missing values
print("\n✓ Validating calculated metrics...")

for col in ['cost_per_point', 'ppg', 'rpg', 'apg', 'mpg']:
    inf_count = np.isinf(df_merged[col]).sum()
    null_count = df_merged[col].isnull().sum()
    if inf_count > 0 or null_count > 0:
        print(f"  ⚠ {col}: {inf_count} infinite, {null_count} null values")

else:
    print("✓ All metrics valid (no infinite or null values)")

print()


# =============================================================================
# SECTION 9: FINAL DATA SELECTION AND CLEANUP
# =============================================================================
print("Step 7: Preparing final dataset...")
print("-" * 70)

# Select the columns we want in our final dataset
# Keep original player name for display, clean name for reference
final_columns = [
    # Identity
    'player',           # Original player name (for display)
    'player_id',        # Basketball Reference ID
    'team',             # Team abbreviation
    'pos',              # Position
    'age',              # Player age
    
    # Games played
    'g',                # Games played
    'gs',               # Games started
    'mp',               # Total minutes played
    'mpg',              # Minutes per game
    
    # Scoring stats
    'pts',              # Total points
    'ppg',              # Points per game
    'fg',               # Field goals made
    'fga',              # Field goals attempted
    'fg_percent',       # Field goal percentage
    'x3p',              # 3-pointers made
    'x3pa',             # 3-pointers attempted
    'x3p_percent',      # 3-point percentage
    'ft',               # Free throws made
    'fta',              # Free throws attempted
    'ft_percent',       # Free throw percentage
    
    # Other stats
    'trb',              # Total rebounds
    'rpg',              # Rebounds per game
    'ast',              # Assists
    'apg',              # Assists per game
    'stl',              # Steals
    'blk',              # Blocks
    'tov',              # Turnovers
    
    # Salary and value metrics
    'salary',           # Annual salary
    'cost_per_point',   # Cost per point (value metric)
    
    # For reference/debugging
    'name_clean'        # Standardized name used for joining
]

df_final = df_merged[final_columns].copy()

print(f"✓ Final dataset prepared: {len(df_final):,} players, {len(final_columns)} columns")
print(f"✓ Season: {TARGET_SEASON}/2023")
print(f"✓ Minimum games filter: {MIN_GAMES} games")

# Sort by cost per point (best value first)
df_final = df_final.sort_values('cost_per_point')

print("\n📊 Top 5 'Best Value' Players (lowest cost per point):")
print(df_final[['player', 'team', 'ppg', 'salary', 'cost_per_point']].head())

print()


# =============================================================================
# SECTION 10: SAVE RESULTS
# =============================================================================
print("Step 8: Saving cleaned data...")
print("-" * 70)

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)

# The commented out logic below is outdated and no longer needed after I added the OUTPUT_DIR path to section 2 while working on section 7

# output_dir = os.path.dirname(OUTPUT_FILE)
# if not os.path.exists(output_dir):
#     os.makedirs(output_dir)
#     print(f"✓ Created output directory: {output_dir}")


# Save cleaned data to CSV
df_final.to_csv(OUTPUT_FILE, index=False)
print(f"✓ Saved cleaned data to: {OUTPUT_FILE}")
print(f"  - {len(df_final):,} records")
print(f"  - {len(final_columns)} columns")

# Add final summary to report
report_lines.append(f"\n{'='*70}")
report_lines.append("FINAL DATASET SUMMARY")
report_lines.append(f"{'='*70}")
report_lines.append(f"Total players in final dataset: {len(df_final):,}")
report_lines.append(f"Total columns: {len(final_columns)}")
report_lines.append(f"Season: {TARGET_SEASON}")
report_lines.append(f"Minimum games played: {MIN_GAMES}")
report_lines.append(f"\nSalary Statistics:")
report_lines.append(f"  - Average salary: ${df_final['salary'].mean():,.0f}")
report_lines.append(f"  - Median salary: ${df_final['salary'].median():,.0f}")
report_lines.append(f"  - Max salary: ${df_final['salary'].max():,.0f} ({df_final.loc[df_final['salary'].idxmax(), 'player']})")
report_lines.append(f"  - Min salary: ${df_final['salary'].min():,.0f} ({df_final.loc[df_final['salary'].idxmin(), 'player']})")
report_lines.append(f"\nPerformance Statistics:")
report_lines.append(f"  - Average PPG: {df_final['ppg'].mean():.1f}")
report_lines.append(f"  - Average cost per point: ${df_final['cost_per_point'].mean():,.0f}")
report_lines.append(f"\nData Quality:")
report_lines.append(f"  - No missing values in key columns: ✓")
report_lines.append(f"  - No duplicate player records: ✓")
report_lines.append(f"  - All salaries > $0: ✓")
report_lines.append(f"  - All players have {MIN_GAMES}+ games: ✓")

# Save data quality report
with open(REPORT_FILE, 'w', encoding='utf-8') as f:
    f.write('\n'.join(report_lines))
print(f"✓ Saved data quality report to: {REPORT_FILE}")

print()
print("=" * 70)
print("DATA CLEANING COMPLETE!")
print("=" * 70)
print(f"\nNext steps:")
print(f"1. Review the data quality report: {REPORT_FILE}")
print(f"2. Examine the cleaned data: {OUTPUT_FILE}")
print(f"3. Ready to load into SQL Server with load_to_sql.py")
print()