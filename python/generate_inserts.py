import pandas as pd

# Load CSV
df = pd.read_csv(r'C:\NBA_Analytics_Project\data\cleaned\cleaned_player_data.csv', encoding='utf-8')

# The 10 problem players
problem_players = ['Moses Brown', 'Nick Richards', 'Tony Bradley', 'Ivica Zubac',
                   'Bismack Biyombo', 'Onyeka Okongwu', 'Jericho Sims', 'Sam Hauser',
                   'Mitchell Robinson', 'DeAndre Jordan']

# Filter to just these 10
missing = df[df['player'].isin(problem_players)]

print("/*")
print("NBA Analytics Project - Phase 2")
print("Script: Insert Missing 10 Players")
print("Generated automatically from CSV")
print("Date: February 19, 2026")
print("*/\n")
print("USE NBA_Analytics;")
print("GO\n")

# Generate INSERT statements
for index, row in missing.iterrows():
    values = []
    
    # Map CSV columns to SQL columns in correct order
    columns_map = [
        'player', 'player_id', 'team', 'pos', 'age',
        'g', 'gs', 'mp', 'mpg', 'pts', 'ppg',
        'fg', 'fga', 'fg_percent',
        'x3p', 'x3pa', 'x3p_percent',
        'ft', 'fta', 'ft_percent',
        'trb', 'rpg', 'ast', 'apg', 'stl', 'blk', 'tov',
        'salary', 'cost_per_point', 'name_clean'
    ]
    
    for col in columns_map:
        val = row[col]
        if pd.isna(val) or val == '' or val is None:
            values.append('NULL')
        elif isinstance(val, str):
            # Escape single quotes in strings
            val_escaped = val.replace("'", "''")
            values.append(f"'{val_escaped}'")
        else:
            values.append(str(val))
    
    insert_stmt = f"""INSERT INTO Player_Stats (
    PlayerName, OriginalPlayerID, Team, Position, Age,
    GamesPlayed, GamesStarted, MinutesPlayed, MinutesPerGame,
    TotalPoints, PointsPerGame, FieldGoalsMade, FieldGoalsAttempted, FieldGoalPercentage,
    ThreePointersMade, ThreePointersAttempted, ThreePointPercentage,
    FreeThrowsMade, FreeThrowsAttempted, FreeThrowPercentage,
    TotalRebounds, ReboundsPerGame, TotalAssists, AssistsPerGame,
    TotalSteals, TotalBlocks, TotalTurnovers,
    Salary, CostPerPoint, NameClean
)
VALUES ({', '.join(values)});
"""
    
    print(insert_stmt)

print("\n-- Verify count")
print("SELECT COUNT(*) as TotalPlayers FROM Player_Stats;")
print("-- Should show: 353")