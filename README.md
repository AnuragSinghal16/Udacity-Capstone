# Immigration Data Engineering Capstone Project

## Project Goal

The goal of this project is to design and implement a data pipeline and data warehouse that integrates multiple datasets related to immigration to the United States.
The warehouse is modeled using a star schema to enable fast, flexible analytical queries that can support reporting, policy research, and trend analysis.

**Key business questions this project enables:**

1. How many immigrants entered the U.S. over time (by year, month, state)?
2. Which cities and airports process the highest number of arrivals?
3. How does immigration correlate with demographics (population, foreign-born residents)?
4. How does immigration correlate with temperature patterns across U.S. cities?

## Datasets

The project integrates the following datasets:

`I94 Immigration Data (provided by US National Tourism and Trade Office)`

~3M records per month in 2016. Includes immigrant ID, age, gender, visa type, arrival/departure dates, port of entry, etc.

`U.S. City Demographics (Open data, census-based)`

Provides city-level demographics such as population, foreign-born count, median age.

`Global Land Temperatures by City (Kaggle / Berkeley Earth)`

Includes average temperature data by city and date.

`Airport Codes (Open data, from DataHub.io)`

Provides airport codes, names, cities, and states.

## Data Model

The warehouse is designed as a star schema:

### Fact Table

`immigration`: Records immigration events (arrival/departure).

### Dimension Tables

`city`: U.S. city-level demographics.

`airport`: Airport details and locations.

`temperature`: Historical temperature data by city/date.

`time`: Timestamps broken down into day, week, month, year, weekday.

See schema diagram:

<img width="645" height="523" alt="star_schema" src="https://github.com/user-attachments/assets/bfaf13c8-efd3-4afc-bf5d-0eb0b361440f" />

This design was chosen because:

Star schemas are optimized for OLAP-style queries (aggregations, roll-ups).
Keeps fact table lean while enabling joins with rich dimensions.
Easy to extend with additional dimensions (e.g., visa categories).


4. Tools & Technologies

`Amazon Redshift`: Cloud data warehouse for scalable storage and analytics.
`S3`: Data lake storage for raw and staging data.
`Python (psycopg2)`: ETL orchestration scripts.
`SQL (Redshift)`: Data modeling, staging, and transformation.
`Airflow (optional)`: Could orchestrate DAGs for production pipelines.
`Spark (optional)`: Could be used for preprocessing very large raw files before Redshift load.

5. ETL Pipeline Steps

Extract: Data is stored in S3 (CSV/Parquet).

Load Staging Tables: COPY commands load data into Redshift staging tables.

Transform & Load Analytics Tables: Data inserted into fact/dim tables using SQL joins and transformations.

Data Quality Checks:

Row count checks ensure no empty tables.

Null checks ensure primary keys are not null.

6. Data Quality Issues Found

During exploration:

Some immigration records had null arrival dates.

Some trips had invalid passenger counts or ages.

Temperature data had missing values in certain years.

Demographics data had duplicate city entries.

These were handled by filtering, removing nulls, and deduplicating during ETL.

7. Update Frequency

The data should be updated monthly because:

Immigration data is published monthly.

Demographics and airport data are relatively static.

Temperature data is daily, but aggregating monthly balances granularity and storage efficiency.

8. Future Scenarios

If the data was increased by 100x:

Use Apache Spark for distributed preprocessing of raw data before loading into Redshift.

Partition data in S3 by year/month to improve load performance.

If the pipelines were run daily by 7am:

Orchestrate with Apache Airflow DAGs.

Schedule ETL tasks to run in sequence (staging → transform → quality checks).

If the database needed to be accessed by 100+ people:

Scale Redshift cluster by adding nodes.

Use Redshift Spectrum or Athena for ad-hoc queries directly on S3.

Implement user roles and permissions to control access.
