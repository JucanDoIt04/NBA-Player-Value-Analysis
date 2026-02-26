CREATE VIEW vw_Player_Stats AS
SELECT  
	PlayerID,
    PlayerName,
    Team,
    Position,
    Age,
    GamesPlayed,
    GamesStarted,
    MinutesPlayed,
    MinutesPerGame,
    TotalPoints,
    PointsPerGame,
    FieldGoalsMade,
    FieldGoalsAttempted,
    FieldGoalPercentage,
    ThreePointersMade,
    ThreePointersAttempted,
    ThreePointPercentage,
    FreeThrowsMade,
    FreeThrowsAttempted,
    FreeThrowPercentage,
    TotalRebounds,
    ReboundsPerGame,
    TotalAssists,
    AssistsPerGame,
    TotalSteals,
    TotalBlocks,
    TotalTurnovers,
    Salary,
    CostPerPoint,
    NameClean,
	-- Calculated column: SalaryBucket
	CASE
		WHEN Salary < 5000000 THEN '0-5M'
		WHEN Salary < 10000000 THEN '5-10M'
		WHEN Salary < 20000000 THEN '10-20M'
		ELSE '20M+'
	END AS SalaryBucket
FROM Player_Stats


