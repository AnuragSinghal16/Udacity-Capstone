import configparser


# CONFIG
config = configparser.ConfigParser()
config.read('dwh.cfg')

# DROP TABLES
staging_immigration_drop = "DROP TABLE IF EXISTS staging_immigration"
staging_demo_drop = "DROP TABLE IF EXISTS staging_demographics"
staging_airport_drop = "DROP TABLE IF EXISTS staging_airports"
staging_temp_drop = "DROP TABLE IF EXISTS staging_temperatures"

immigration_table_drop = "DROP TABLE IF EXISTS immigration"
city_table_drop = "DROP TABLE IF EXISTS cities"
airport_table_drop = "DROP TABLE IF EXISTS airports"
temperature_table_drop = "DROP TABLE IF EXISTS temperatures"

# CREATE TABLES
staging_immigration_table_create = ("""
CREATE TABLE staging_immigration (
    cicid BIGINT,
    i94yr INT,
    i94mon INT,
    i94cit INT,
    i94res INT,
    i94port VARCHAR,
    arrdate BIGINT,
    depdate BIGINT,
    i94mode INT,
    i94addr VARCHAR,
    i94bir INT,
    gender VARCHAR,
    airline VARCHAR,
    admnum BIGINT,
    dtadfile VARCHAR,
    visatype VARCHAR
);
""")

staging_demo_table_create = ("""
CREATE TABLE staging_demographics (
    city VARCHAR,
    state VARCHAR,
    median_age FLOAT,
    male_population INT,
    female_population INT,
    total_population INT,
    foreign_born INT,
    race VARCHAR,
    count INT
);
""")

staging_airport_table_create = ("""
CREATE TABLE staging_airports (
    ident VARCHAR,
    type VARCHAR,
    name VARCHAR,
    elevation_ft INT,
    iso_country VARCHAR,
    iso_region VARCHAR,
    municipality VARCHAR,
    gps_code VARCHAR,
    iata_code VARCHAR,
    local_code VARCHAR,
    coordinates VARCHAR
);
""")

staging_temp_table_create = ("""
CREATE TABLE staging_temperatures (
    dt DATE,
    AverageTemperature FLOAT,
    AverageTemperatureUncertainty FLOAT,
    City VARCHAR,
    Country VARCHAR,
    Latitude VARCHAR,
    Longitude VARCHAR
);
""")

# FACT & DIMENSION TABLES
immigration_table_create = ("""
CREATE TABLE immigration (
    immigration_id BIGINT PRIMARY KEY,
    year INT,
    month INT,
    city_code VARCHAR,
    state_code VARCHAR,
    gender VARCHAR,
    age INT,
    visa_number BIGINT,
    arrival_date DATE,
    departure_date DATE
);
""")

city_table_create = ("""
CREATE TABLE cities (
    city VARCHAR,
    state VARCHAR,
    median_age FLOAT,
    total_population INT,
    foreign_born INT
);
""")

airport_table_create = ("""
CREATE TABLE airports (
    airport_id VARCHAR PRIMARY KEY,
    name VARCHAR,
    city VARCHAR,
    state VARCHAR,
    iata_code VARCHAR
);
""")

temperature_table_create = ("""
CREATE TABLE temperatures (
    city VARCHAR,
    country VARCHAR,
    dt DATE,
    avg_temperature FLOAT
);
""")

# staging
staging_immigration_copy = ("""
COPY staging_immigration
FROM {}
IAM_ROLE {}
FORMAT AS PARQUET;
""").format("{}", "{}")  # replace later in etl.py

staging_demo_copy = ("""
COPY staging_demographics
FROM {}
IAM_ROLE {}
CSV IGNOREHEADER 1;
""").format("{}", "{}")

staging_airport_copy = ("""
COPY staging_airports
FROM {}
IAM_ROLE {}
CSV IGNOREHEADER 1;
""").format("{}", "{}")

staging_temp_copy = ("""
COPY staging_temperatures
FROM {}
IAM_ROLE {}
CSV IGNOREHEADER 1;
""").format("{}", "{}")

# INSERT RECORDS

# FACT TABLE

fact_immigration_insert = ("""
INSERT INTO immigration (immigration_id, year, month, city_code, state_code, gender, age, visa_type, arrival_date, departure_date)
SELECT DISTINCT
       cicid AS immigration_id,
       i94yr AS year,
       i94mon AS month,
       i94port AS city_code,
       i94addr AS state_code,
       gender,
       CAST(i94bir AS INT) AS age,
       visatype AS visa_type,
       arrdate,
       depdate
FROM staging_immigration
WHERE cicid IS NOT NULL;
""")

# DIMENSION TABLES

dim_city_insert = ("""
INSERT INTO city (city, state, median_age, total_population, foreign_born)
SELECT DISTINCT
       city,
       state,
       CAST(median_age AS FLOAT),
       CAST(total_population AS INT),
       CAST(foreign_born AS INT)
FROM staging_demographics
WHERE city IS NOT NULL;
""")

dim_airport_insert = ("""
INSERT INTO airport (airport_id, name, city, state, iata_code)
SELECT DISTINCT
       ident AS airport_id,
       name,
       municipality AS city,
       iso_region AS state,
       iata_code
FROM staging_airports
WHERE ident IS NOT NULL;
""")

dim_temperature_insert = ("""
INSERT INTO temperature (date, city, country, avg_temperature)
SELECT DISTINCT
       dt::date AS date,
       city,
       country,
       avg_temperature
FROM staging_temperature
WHERE avg_temperature IS NOT NULL;
""")

dim_time_insert = ("""
INSERT INTO time (start_time, hour, day, week, month, year, weekday)
SELECT DISTINCT
       arrdate::date AS start_time,
       EXTRACT(HOUR FROM arrdate) AS hour,
       EXTRACT(DAY FROM arrdate) AS day,
       EXTRACT(WEEK FROM arrdate) AS week,
       EXTRACT(MONTH FROM arrdate) AS month,
       EXTRACT(YEAR FROM arrdate) AS year,
       TO_CHAR(arrdate, 'Day') AS weekday
FROM staging_immigration
WHERE arrdate IS NOT NULL;
""")
                            

# QUERY LISTS
# QUERY LISTS for IMMIGRATION PROJECT

# Drop tables
drop_table_queries = [
    staging_immigration_drop,
    staging_demo_drop,
    staging_temp_drop,
    staging_airport_drop,
    immigration_table_drop,
    city_table_drop,
    airport_table_drop,
    temperature_table_drop
]

# Create tables
create_table_queries = [
    staging_immigration_table_create,
    staging_demo_table_create,
    staging_temp_table_create,
    staging_airport_table_create,
    immigration_table_create,
    city_table_create,
    airport_table_create,
    temperature_table_create
]

# Copy into staging
copy_table_queries = [
    staging_immigration_copy,
    staging_demo_copy,
    staging_temp_copy,
    staging_airport_copy
]

# Insert into analytics (star schema) tables
insert_table_queries = [
    fact_immigration_insert,
    dim_city_insert,
    dim_airport_insert,
    dim_temperature_insert,
    dim_time_insert
]
  



