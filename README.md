# NBA Player Value Analysis — 2022 Season

An end-to-end analytics pipeline analyzing NBA player salary efficiency using Python, SQL Server, and Power BI.

---

## Project Summary

This project answers a core business question: **Which NBA players provide the most scoring production per dollar of salary?**

Built as a portfolio project demonstrating the full data lifecycle — from raw CSV files through ETL cleaning, relational database storage, SQL analytics, and interactive dashboards.

**Key finding:** The top 10 undervalued players collectively cost $6.8M in salary and produced 5,055 points. The top 10 overvalued players cost $249M and produced just 3,783 points — 36x more expensive for 25% fewer points.

---

## Tech Stack

| Layer | Technology |
|-------|------------|
| Data Cleaning / ETL | Python 3.12 (pandas, numpy, pyodbc) |
| Database | SQL Server Express |
| Query Development | T-SQL (SSMS) |
| Visualization | Power BI Desktop |
| Version Control | GitHub |

---

## Dashboard Pages

**Page 1 — Executive Insights**
- KPI cards: 353 total players, $10.27M average salary, $16.26K average cost per point
- Top 10 undervalued and overvalued player tables with conditional formatting
- Average cost per point by position (Centers most expensive at $19.93K, Shooting Guards most efficient at $13.61K)
- Position and salary slicers

**Page 2 — Player Deep Dive**
- Scatter plot: Salary vs. Points Per Game, bubble size = Games Played, color = Position
- Identifies outliers — high salary/low production and high production/low salary players
- Player Name, Position, and Salary slicers for interactive exploration

**Page 3 — Player Data**
- Full data table with all 353 players and all statistical columns
- Team, Position, Player Name, and Salary filters for ad-hoc analysis

---

## Repository Structure

```
NBA-Analytics-Project/
├── data/
│   ├── cleaned/
│      ├── cleaned_player_data.csv    # 353 players, analysis-ready
│      ├── unmatched_stats.csv        # 90 players without salary data
│      ├── unmatched_salary.csv       # 221 salary records without stats
│      └── data_quality_report.txt    # ETL validation summary
│   ├── raw/
│      ├── raw_player_salary_data/    # Source salary data
│      ├── raw_player_stat_data/      # Source statistical data
├── powerbi/
│   ├── NBA Player Value Analysis - 2022 Season.pbip
│   ├── NBA Player Value Analysis - 2022 Season.Report/
│   └── NBA Player Value Analysis - 2022 Season.SemanticModel/
├── python/
│   ├── data_cleaning.py          # Phase 1: ETL pipeline
│   ├── load_to_sql.py            # Phase 2: CSV to SQL Server loader
│   └── generate_inserts.py       # Phase 2: Auto-generates INSERT SQL for problem records
├── sql/
│   ├── 01_create_database.sql    # Creates NBA_Analytics database
│   ├── 02_create_table_player_stats.sql  # Player_Stats table with constraints
│   ├── 03_insert_missing_players.sql     # Inserts for 10 NaN-affected players
│   ├── 04_Query_Development.sql  # 6 analytical queries
│   └── vw_player_stats.sql       # View with SalaryBucket calculated column
├── screenshots/
│   ├── page1_executive_insights.png
│   ├── page2_player_deep_dive.png
│   └── page3_player_data.png
└── README.md
```

**NOTE: The dashboard requires a local SQL Server Express instance with the NBA_Analytics database loaded, and the SQL scripts in the sql/ folder can be used to recreate it.**

---

## Data Pipeline

```
Player_Totals.csv  ──┐
                      ├──▶  data_cleaning.py  ──▶  cleaned_player_data.csv
Nba_Player_Salaries.csv ──┘         │
                                     ▼
                              load_to_sql.py
                                     │
                                     ▼
                         SQL Server: Player_Stats table
                                     │
                                     ▼
                          vw_Player_Stats (view)
                                     │
                                     ▼
                         Power BI: 3-page dashboard
```

**Match rate:** 353 of 443 players matched across both datasets = **79.7%**

---

## Key Technical Challenges Solved

**Python ETL**
- Discovered source data uses `2TM`/`3TM`/`4TM` (not `TOT`) for traded players — resolved through raw data inspection
- Resolved UTF-8 encoding issues for international player names (Luka Dončić, Alperen Şengün, etc.)
- Managed pandas 3.0.0 breaking changes — pinned to 2.2.3 for stability

**SQL Loading**
- Resolved SQL Server transaction rollback issue — switched from batch commits to row-by-row commits
- Multi-layer NaN handling for players with zero free throw or three-point attempts
- Auto-generated INSERT script for 10 problem records using generate_inserts.py

**SQL Development**
- Window functions: `ROW_NUMBER() OVER(PARTITION BY Position ORDER BY CostPerPoint)` for best value per position
- CASE statement salary tiers with custom ORDER BY
- View with `SalaryBucket` calculated column to simplify Power BI connection

---

## Metric Limitations

Cost per point measures **scoring efficiency only**. It does not capture:
- Defensive contributions (blocks, steals, rim protection)
- Playmaking value (assists, floor spacing, pick-and-roll ability)
- Rebounding

Players like Draymond Green and Rudy Gobert would rank poorly by this metric despite being highly valuable. A more complete analysis would incorporate PER, Win Shares, VORP, and defensive ratings.

---

## Dataset

- **Source:** Basketball Reference (player statistics) and publicly available NBA salary data
- **Season:** 2022/2023
- **Players included:** 353 (20+ games played, matched salary data)
- **Columns:** 30 per player (identification, game stats, shooting percentages, salary, cost per point)

---

## About

Built by Judah, Data Quality Analyst with expertise in SQL, Power BI, and Python ETL. This project was developed to demonstrate end-to-end data analytics capabilities as a portfolio piece.
