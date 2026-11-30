# Gans — Data Engineering Project

## Project Overview

Gans is an e-scooter sharing company. This project develops a data engineering pipeline to support demand forecasting and scooter distribution using city, population, weather and flight arrival data.

## Data Sources

- Wikipedia — City information and population data
- OpenWeatherMap API — Five-day weather forecasts
- AeroDataBox API — Scheduled flight arrivals

## Cities Covered

- Berlin
- Hamburg
- Munich

## Technologies Used

- Python
- Pandas
- BeautifulSoup
- Requests
- SQLAlchemy
- PyMySQL
- MySQL
- Google Colab
- Cron
- Python-dotenv

## Database Structure

The relational MySQL database contains five tables:

| Table | Initial records |
|---|---:|
| cities | 3 |
| population | 3 |
| airports | 3 |
| weather | 120 |
| flights | 652 |

Primary keys, foreign keys and unique constraints support data integrity and duplicate prevention.

## ETL Pipeline

**Extract:** Collect information from Wikipedia and external APIs.

**Transform:** Clean data, standardize timestamps to German local time, map city identifiers and check flight records for missing values and duplicates.

**Load:** Store data in MySQL. Weather and flight pipelines use upsert operations to insert new records and update existing records.

## Project Structure

- db_connection.py — MySQL connection
- weather.py — Weather ETL pipeline
- flights.py — Flight ETL pipeline
- cities_population.ipynb — City and population web scraping
- schema.sql — MySQL database structure
- main.py — Daily pipeline execution
- requirements.txt — Python dependencies
- .gitignore — Excludes sensitive configuration files

## Installation

Install the required Python packages:

```bash
pip install -r requirements.txt
```

Configure a local .env file containing database credentials and API keys.

## Running the Pipeline

```bash
python main.py
```

## Automation

The weather and flight pipelines are scheduled to run daily at 08:00 using cron.

The local computer and MySQL server must be running for scheduled execution.

## Security

Database credentials and API keys are stored separately in a local .env file and must not be uploaded to GitHub.

## Limitations and Future Improvements

- Automated population refresh
- Cloud database deployment and scheduling
- Improved handling of flight cancellations and schedule changes across midnight
- Monitoring and error notifications
- Predictive analysis for scooter demand

## Project Results

The initial data collection successfully integrated information for three German cities: Berlin, Hamburg and Munich.

| Dataset | Records |
|---|---:|
| Cities | 3 |
| Population | 3 |
| Airports | 3 |
| Weather forecasts | 120 |
| Flight arrivals | 652 |
| Total | 781 |

The flight dataset contained no missing values or exact duplicate records after validation.

## Challenges and Solutions

- **Web scraping:** Different Wikipedia page structures required flexible extraction and coordinate conversion.
- **API integration:** JSON responses were transformed into structured Pandas DataFrames.
- **Time zones:** Weather and flight timestamps were standardized to German local time.
- **Duplicate records:** Python validation and MySQL unique constraints were implemented to reduce duplication.
- **Database integration:** Primary and foreign keys were used to establish relationships between datasets.
- **Automation:** Cron was configured to execute the weather and flight pipelines daily.
- **Security:** Sensitive credentials were separated from the source code using environment configuration.

## Skills Developed

- Web scraping with BeautifulSoup
- REST API integration and JSON processing
- Data cleaning and transformation with Pandas
- Python functions and loops
- Relational database design
- MySQL, SQLAlchemy and PyMySQL
- ETL pipeline development
- Task scheduling with cron
- Project documentation and GitHub version control

## Business Value

The integrated database provides Gans with a foundation for analyzing how population, weather conditions and incoming flights may influence scooter demand and support fleet distribution decisions.

## Conclusion

The project establishes a relational database and automated weather and flight ETL pipelines, providing a foundation for data-driven scooter distribution decisions.
