/*
NBA Analytics Project - Phase 2
Script: Player_Stats Table Creation
Author: Judah
Date: February 12, 2026
Purpose: Creates the main Player_Stats table with business rule constraints
*/

USE NBA_Analytics;
GO


CREATE TABLE Player_Stats (
	-- Primary Key: Auto-incrementing ID (better than using player name)
	PlayerID INT IDENTITY(1,1) PRIMARY KEY,

	-- Player Identification
	PlayerName VARCHAR(100) NOT NULL,						-- player (original player name)
	OriginalPlayerID VARCHAR(50),							-- player_id from source (might have special characters)
	Team VARCHAR(3) NOT NULL,								-- team (team abbreviation)
	Position VARCHAR(5),									-- pos
	Age INT,												-- age (player age)

	-- Game Statistics
	GamesPlayed INT NOT NULL,								-- g
	GamesStarted INT,										-- gs
	MinutesPlayed INT,										-- mp (total minutes)
	MinutesPerGame DECIMAL(4,1),							-- mpg

	-- Scoring Statistics
	TotalPoints INT NOT NULL,								-- pts
	PointsPerGame DECIMAL(4,1),								-- ppg
	FieldGoalsMade INT,										-- fg
	FieldGoalsAttempted INT,								-- fga
	FieldGoalPercentage DECIMAL(4,3),						-- fg_percent
	ThreePointersMade INT,									-- x3p
	ThreePointersAttempted INT,								-- x3pa
	ThreePointPercentage DECIMAL(4,3),						-- x3p_percent
	FreeThrowsMade INT,										-- ft
	FreeThrowsAttempted INT,								-- fta
	FreeThrowPercentage DECIMAL(4,3),						-- ft_percent

	-- Other Statistics
	TotalRebounds INT,										-- trb
	ReboundsPerGame DECIMAL(4,1),							-- rpg
	TotalAssists INT,										-- ast
	AssistsPerGame DECIMAL(4,1),							-- apg
	TotalSteals INT,										-- stl
	TotalBlocks INT,										-- blk
	TotalTurnovers INT,										-- tov

	-- Financial Data
	Salary MONEY NOT NULL,									-- salary (annual salary for 2022/2023)
	CostPerPoint MONEY,										-- cost_per_point (calculated)

	-- Data Quality
	NameClean VARCHAR(100),									-- name_clean (standardized name used for joining)

	-- Constraints
	CONSTRAINT CHK_GamesPlayed CHECK (GamesPlayed >= 20),	-- Business rule
	CONSTRAINT CHK_Salary Check (salary > 0)				-- Business rule
	);
GO