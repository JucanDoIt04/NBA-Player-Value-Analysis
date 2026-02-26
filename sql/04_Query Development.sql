-- Query 1: Top 10 Undervalued Players
SELECT TOP 10 PlayerName, Team, Position, Age, GamesPlayed, MinutesPerGame,
			  TotalPoints, PointsPerGame, TotalTurnovers, Salary, CostPerPoint
FROM Player_Stats
ORDER BY CostPerPoint


-- Query 2: Top 10 Overvalued Players
SELECT TOP 10 PlayerName, Team, Position, Age, GamesPlayed, MinutesPerGame,
			  TotalPoints, PointsPerGame, TotalTurnovers, Salary, CostPerPoint
FROM Player_Stats
ORDER BY CostPerPoint DESC


-- Query 3: Average Cost Per Point by Position
SELECT Position, AvgCostPerPoint
FROM
	(SELECT Position, AVG(CostPerPoint) AS AvgCostPerPoint
	 FROM Player_Stats
	 GROUP BY Position) a


-- Query 4: Salary Tier Analysis
SELECT
	   AVG(CostPerPoint) AS AvgCostPerPoint,
	   SalaryBucket
FROM
	(SELECT Salary, CostPerPoint,
		CASE
			WHEN Salary < 5000000 THEN '0-5M'
			WHEN Salary < 10000000 THEN '5-10M'
			WHEN Salary < 20000000 THEN '10-20M'
			ELSE '20M+'
		END AS SalaryBucket
	FROM Player_Stats) a
GROUP BY SalaryBucket
ORDER BY 
	CASE SalaryBucket
		WHEN '0-5M' THEN 1
		WHEN '5-10M' THEN 2
		WHEN '10-20M' THEN 3
		WHEN '20M+' THEN 4
	END


-- Query 5: Best Value Player Per Position
;WITH RankedPlayers AS (
SELECT PlayerName, 
		   Position, 
		   CostPerPoint,
		   ROW_NUMBER() OVER(PARTITION BY Position ORDER BY CostPerPoint) AS RN
	FROM Player_Stats
)
SELECT PlayerName,
	   Position,
	   CostPerPoint
FROM RankedPlayers
WHERE RN = 1





