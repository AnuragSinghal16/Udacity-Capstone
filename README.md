# Immigration Data Engineering Capstone Project

## Project Overview

The purpose of this project is to design and implement a data warehouse solution for analyzing U.S. immigration trends in relation to city demographics, airport activity, and temperature data. The final data model enables analytics-ready queries to study questions like:

1. What are the top U.S. entry ports by immigration volume?
2. How do immigration trends vary by city demographics?
3. Do immigration patterns correlate with seasonal temperature changes?

The solution uses:

1. AWS S3 for raw data storage
2. Amazon Redshift as the data warehouse
3. Python & SQL for ETL pipelines
4. Data quality checks to ensure reliable outputs

## Datasets

This project uses four datasets (all provided by Udacity):

`Immigration Data` (SAS parquet, ~3M+ rows/month) - Stored in S3, partitioned by month/year; Fact source for immigration entries into the U.S.

`U.S. City Demographics` (CSV) - Contains population, median age, race distribution, foreign-born statistics per city.

`Airport Codes` (CSV) - Metadata on U.S. airports including IATA codes, names, and municipalities.

`Global Land Temperatures` (CSV) - Historical temperature data by city, useful for contextual analysis.

## Data Model

Schema: Star Schema

### Fact Table

`immigration`

1. Grain: one record per immigrant entry into the U.S.
2. Key fields: `immigration_id`, `year`, `month`, `city_code`, `state_code`

### Dimension Tables

1. cities: demographics info per U.S. city
2. airports: metadata about airports by city/state
3. temperatures: temperature readings by city and date

### Why Star Schema?

<img width="645" height="523" alt="star_schema" src="https://github.com/user-attachments/assets/bfaf13c8-efd3-4afc-bf5d-0eb0b361440f" />

This design was chosen because:

1. Star schemas are optimized for OLAP-style queries (aggregations, roll-ups).
2. Keeps fact table lean while enabling joins with rich dimensions.
3. Easy to extend with additional dimensions (e.g., visa categories).

## Data Dictionary

1. `immigration`

| Column          | Type    | Description                           |
| --------------- | ------- | ------------------------------------- |
| immigration\_id | BIGINT  | Unique identifier for immigrant entry |
| year            | INT     | Year of arrival                       |
| month           | INT     | Month of arrival                      |
| city\_code      | VARCHAR | Port of entry city code               |
| state\_code     | VARCHAR | Destination state                     |
| gender          | VARCHAR | Gender of immigrant                   |
| age             | INT     | Age of immigrant                      |
| visa\_number    | BIGINT  | Visa reference number                 |
| arrival\_date   | DATE    | Date of arrival                       |
| departure\_date | DATE    | Date of departure                     |

2. `cities`

| Column            | Type    | Description                      |
| ----------------- | ------- | -------------------------------- |
| city              | VARCHAR | City name                        |
| state             | VARCHAR | U.S. state                       |
| median\_age       | FLOAT   | Median age                       |
| total\_population | INT     | Population size                  |
| foreign\_born     | INT     | Number of foreign-born residents |

3. `airports`

| Column      | Type    | Description               |
| ----------- | ------- | ------------------------- |
| airport\_id | VARCHAR | Unique airport identifier |
| name        | VARCHAR | Airport name              |
| city        | VARCHAR | City served               |
| state       | VARCHAR | State code                |
| iata\_code  | VARCHAR | IATA code                 |

4. `temperatures`

| Column           | Type    | Description         |
| ---------------- | ------- | ------------------- |
| city             | VARCHAR | City name           |
| country          | VARCHAR | Country             |
| dt               | DATE    | Observation date    |
| avg\_temperature | FLOAT   | Average temperature |

## ETL Pipeline

1. **Staging**

  - Data loaded from S3 into staging tables in Redshift.
  - COPY command handles efficient bulk loading.

2. **Transformation**

  - Convert SAS dates to standard SQL dates.
  - Normalize city/state codes.
  - Filter invalid/null values.

3. **Load into Analytics Tables**
   
  - Data inserted into final fact and dimension tables.
  - Ensures referential integrity and analytical usability.

### Data Quality Checks
Two quality checks are implemented in scripts/quality_checks.py:

1. Row Count Check → verifies that each table has records (immigration, cities, airports, temperatures).
2. Column Null Check → ensures that critical columns (e.g., immigration.immigration_id, cities.city) are not entirely NULL.

## Execution

1. Run table creation:

`python create_tables.py`

2. Run ETL pipeline:

`python etl.py`

3. Quality checks run automatically at the end of ETL


## Future Scenarios

1. *If the data was increased by 100x*

- Use distributed processing (Spark on EMR) to pre-process large immigration datasets.
- Partition staging tables by year/month for parallelism.
- Consider Redshift Spectrum or Athena for querying data directly from S3.

2. *If pipelines must run daily by 7am*

- Use Apache Airflow to orchestrate ETL jobs with DAG scheduling.
- Airflow ensures retries, monitoring, and alerts on failure.

3. *If the database must support 100+ concurrent users*

- Enable Redshift RA3 with concurrency scaling (auto-scaling clusters).
- Alternatively, consider Snowflake or BigQuery for higher elasticity.
