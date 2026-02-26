"""
NBA Analytics Project - Phase 2
Script: load_to_sql.py
Purpose: Load cleaned player data from CSV into SQL Server
Author: Judah
Date: February 2026
"""

import pandas as pd
import pyodbc
import sys

# ============================================================================
# SECTION 1: CONFIGURATION
# ============================================================================

# File paths (UPDATE THIS to match your actual path)
CSV_FILE = r'C:\NBA_Analytics_Project\data\cleaned\cleaned_player_data.csv'

# SQL Server connection settings
SERVER = 'localhost\\SQLEXPRESS'  # Could also use JUDAHS-DEVICE\\SQLEXPRESS but your personal server instance won't be useable to anyone else and could break if you rename your PC
DATABASE = 'NBA_Analytics'
TRUSTED_CONNECTION = 'yes'  # Uses Windows Authentication

# ============================================================================
# SECTION 2: ESTABLISH DATABASE CONNECTION
# ============================================================================

def create_connection():
    """
    Creates connection to SQL Server using Windows Authentication
    Returns connection object or None if failed
    """
    try:
        connection_string = (
            f'DRIVER={{SQL Server}};'
            f'SERVER={SERVER};'
            f'DATABASE={DATABASE};'
            f'Trusted_Connection={TRUSTED_CONNECTION};'
        )
        
        conn = pyodbc.connect(connection_string)
        print(f"✓ Connected to SQL Server: {SERVER}")
        print(f"✓ Database: {DATABASE}")
        return conn
        
    except pyodbc.Error as e:
        print(f"✗ Connection failed: {e}")
        return None

# ============================================================================
# SECTION 3: LOAD AND VALIDATE CSV DATA
# ============================================================================

def load_csv_data(csv_path):
    """
    Loads cleaned player data from CSV
    Returns pandas DataFrame or None if failed
    """
    try:
        # Read CSV with UTF-8 encoding (important for international names)
        df = pd.read_csv(csv_path, encoding='utf-8', na_values=['', ' ', 'NA'])
        
        print(f"\n✓ CSV loaded successfully")
        print(f"✓ Total records: {len(df)}")
        print(f"✓ Columns: {len(df.columns)}")
        
        # Quick validation
        if len(df) == 0:
            print("✗ ERROR: CSV is empty!")
            return None
            
        return df
        
    except FileNotFoundError:
        print(f"✗ ERROR: File not found: {csv_path}")
        return None
    except Exception as e:
        print(f"✗ ERROR loading CSV: {e}")
        return None

# ============================================================================
# SECTION 4: INSERT DATA INTO SQL SERVER
# ============================================================================

def insert_data(conn, df):
    """
    Inserts DataFrame rows into Player_Stats table
    Uses parameterized queries to prevent SQL injection
    """
    cursor = conn.cursor()
    
    # AGGRESSIVE NULL HANDLING - catches everything
    print("\nCleaning data before insert...")
    print(f"Before cleaning - NaN in ft_percent: {df['ft_percent'].isna().sum()}")
    print(f"Before cleaning - NaN in x3p_percent: {df['x3p_percent'].isna().sum()}")
    
    # Replace any whitespace-only strings with None
    df = df.replace(r'^\s*$', None, regex=True)
    # Convert all remaining NaN to None
    df = df.where(pd.notna(df), None)
    
    print(f"After cleaning - None in ft_percent: {df['ft_percent'].isna().sum()}")
    print(f"After cleaning - None in x3p_percent: {df['x3p_percent'].isna().sum()}")
    
    # Sample check
    print("\nSample of players with previously problematic data:")
    problem_players = ['Moses Brown', 'Nick Richards', 'Tony Bradley', 'Ivica Zubac',
                       'Bismack Biyombo', 'Onyeka Okongwu', 'Jericho Sims', 
                       'Sam Hauser', 'Mitchell Robinson','DeAndre Jordan']
    for player in problem_players:
        if player in df['player'].values:
            row = df[df['player'] == player].iloc[0]
            print(f"  {player}: ft_percent={row['ft_percent']}, x3p_percent={row['x3p_percent']}")

    print("\nDEBUG - Detailed type and value inspection:")
    for player in problem_players:
        if player in df['player'].values:
            row = df[df['player'] == player].iloc[0]
            print(f"  {player}:")
            print(f"    ft_percent: type={type(row['ft_percent'])}, value={repr(row['ft_percent'])}")
            print(f"    x3p_percent: type={type(row['x3p_percent'])}, value={repr(row['x3p_percent'])}")

    # SQL INSERT statement with parameters
    insert_query = """
        INSERT INTO Player_Stats (
            PlayerName, OriginalPlayerID, Team, Position, Age,
            GamesPlayed, GamesStarted, MinutesPlayed, MinutesPerGame,
            TotalPoints, PointsPerGame, 
            FieldGoalsMade, FieldGoalsAttempted, FieldGoalPercentage,
            ThreePointersMade, ThreePointersAttempted, ThreePointPercentage,
            FreeThrowsMade, FreeThrowsAttempted, FreeThrowPercentage,
            TotalRebounds, ReboundsPerGame,
            TotalAssists, AssistsPerGame,
            TotalSteals, TotalBlocks, TotalTurnovers,
            Salary, CostPerPoint, NameClean
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """
    
    successful_inserts = 0
    failed_inserts = 0
    
    print("\nInserting data into SQL Server...")
    
    # Iterate through DataFrame rows
    for index, row in df.iterrows():
        try:
            cursor.execute(insert_query, 
                row['player'],
                row['player_id'],
                row['team'],
                row['pos'],
                row['age'],
                row['g'],
                row['gs'],
                row['mp'],
                row['mpg'],
                row['pts'],
                row['ppg'],
                row['fg'],
                row['fga'],
                row['fg_percent'],
                row['x3p'],
                row['x3pa'],
                row['x3p_percent'],
                row['ft'],
                row['fta'],
                row['ft_percent'],
                row['trb'],
                row['rpg'],
                row['ast'],
                row['apg'],
                row['stl'],
                row['blk'],
                row['tov'],
                row['salary'],
                row['cost_per_point'],
                row['name_clean']
            )
            
            # COMMIT EACH ROW IMMEDIATELY (slower but safer)
            conn.commit()
            
            successful_inserts += 1
            
            if (index + 1) % 50 == 0:
                print(f"  Processed {index + 1} records...")
                
        except pyodbc.Error as e:
            failed_inserts += 1
            # Rollback this failed insert
            conn.rollback()
            print(f"  ✗ Failed row {index}: {row['player']} - {e}")
    
    print("\n✓ All successful inserts committed")
    
    # Verify immediately after commit
    cursor.execute("SELECT COUNT(*) FROM Player_Stats")
    count_after_commit = cursor.fetchone()[0]
    print(f"✓ Rows in table immediately after commit: {count_after_commit}")
    
    print(f"\n{'='*60}")
    print(f"Insert Summary:")
    print(f"  ✓ Successful: {successful_inserts}")
    print(f"  ✗ Failed: {failed_inserts}")
    print(f"  Total: {successful_inserts + failed_inserts}")
    print(f"  In database: {count_after_commit}")
    print(f"{'='*60}")
    
    cursor.close()
    return successful_inserts, failed_inserts
# ============================================================================
# SECTION 5: VALIDATE LOADED DATA
# ============================================================================

def validate_load(conn, expected_count):
    """
    Validates that data loaded correctly
    Checks record count and displays sample records
    """
    cursor = conn.cursor()
    
    print("\nValidating loaded data...")
    
    # Check total record count
    cursor.execute("SELECT COUNT(*) FROM Player_Stats")
    actual_count = cursor.fetchone()[0]
    
    print(f"  Expected records: {expected_count}")
    print(f"  Actual records: {actual_count}")
    
    if actual_count == expected_count:
        print("  ✓ Record count matches!")
    else:
        print(f"  ✗ WARNING: Count mismatch! Difference: {abs(actual_count - expected_count)}")
    
    # Display first 5 records
    print("\nFirst 5 records in database:")
    cursor.execute("""
        SELECT TOP 5 
            PlayerID, PlayerName, Team, Position, 
            TotalPoints, Salary, CostPerPoint
        FROM Player_Stats
        ORDER BY PlayerID
    """)
    
    for row in cursor.fetchall():
        print(f"  ID:{row[0]} | {row[1]} ({row[2]}-{row[3]}) | {row[4]} pts | ${row[5]:,.0f} | ${row[6]:,.0f}/pt")
    
    cursor.close()

# ============================================================================
# SECTION 6: MAIN EXECUTION
# ============================================================================

def main():
    """
    Main execution function
    Orchestrates the entire data loading process
    """
    print("="*60)
    print("NBA Analytics - Phase 2: Load Data to SQL Server")
    print("="*60)
    
    # Step 1: Load CSV
    df = load_csv_data(CSV_FILE)
    if df is None:
        print("\nExiting due to CSV load error.")
        sys.exit(1)
    
    # Step 2: Connect to SQL Server
    conn = create_connection()
    if conn is None:
        print("\nExiting due to connection error.")
        sys.exit(1)
    
    # Step 3: Insert data
    successful, failed = insert_data(conn, df)
    
    # Step 4: Validate
    validate_load(conn, len(df))
    
    # Step 5: Close connection
    conn.close()
    print("\n✓ Connection closed")
    print("\nData load complete!")

# ============================================================================
# RUN SCRIPT
# ============================================================================

if __name__ == "__main__":
    main()