# Recruitment Analytics Dashboard

This project is a **Recruitment Analytics Dashboard** designed to solve typical recruiting operations problems: tracking application volume, screening success rates, interview performance, hiring conversion rates, average time-to-hire, and individual recruiter performance.

## Project Portfolio Description
> Built a Recruitment Analytics Dashboard using Python, SQL, PostgreSQL, Tableau, and Apache Airflow to track candidate pipelines, interview performance, hiring conversions, and recruiter productivity. Designed automated ETL workflows and interactive dashboards to support data-driven recruitment decisions and process optimization.

---

## Tech Stack
* **Data Sources**: CSV files, synthetic dataset generator
* **Processing**: Python, Pandas, Numpy
* **Database (Simulation)**: SQL queries & SQLite (with SQL scripts ready for PostgreSQL)
* **Dashboard / Visualization**: Streamlit (web presentation), Plotly (3D plots and animated graphs)
* **Orchestration**: Apache Airflow DAG

---

## Architecture
```text
Candidates, Interviews, Offers Data (CSV)
                 │
                 ▼
         Python ETL script
                 │
                 ▼
   PostgreSQL / SQLite Database
                 │
                 ▼
         Analytics Tables
                 │
                 ▼
 Streamlit App / Tableau Dashboard
```

---

## Folder Structure
```text
recruitment-analytics-dashboard/
├── data/                       # Contains generated CSV datasets
│   ├── processed/              # Cleaned and processed files for fast caching
│   ├── candidates.csv
│   ├── interviews.csv
│   └── offers.csv
│
├── sql/                        # Database scripts
│   ├── schema.sql              # Table DDL
│   └── queries.sql             # Analytics SQL queries
│
├── etl/                        # Data scripts
│   ├── generator.py            # Generates synthetic data
│   ├── extract.py              # Reads raw data
│   ├── transform.py            # Clean and aggregate metrics
│   └── load.py                 # Exports transformed datasets
│
├── airflow/                    # Apache Airflow orchestrator DAG
│   └── recruitment_dag.py
│
├── app.py                      # Main Streamlit web application
├── README.md                   # This documentation file
└── requirements.txt            # Python dependencies
```

---

## Getting Started

### 1. Installation
Clone the repository and install the dependencies:
```bash
pip install -r requirements.txt
```

### 2. Generate Initial Data & Run ETL
To generate the synthetic data and process it:
```bash
python etl/generator.py
python etl/load.py
```

### 3. Start the Web App
Run the Streamlit server:
```bash
streamlit run app.py
```

---

## Key Dashboard Pages

1. **Executive Overview**: High-level KPIs (Applications, Screened, Interviewed, Offers, Hired, Hiring Rate, Acceptance Rate) and historical application animations.
2. **Recruitment Funnel**: Visual transition graphs showing conversion rates at each hiring stage.
3. **Role Analytics**: Interactive 3D Scatter plot modeling Candidate Score vs. Experience vs. Salary, grouped by job role.
4. **College Analytics**: Metrics grouped by college tiers, showcasing selections and conversion rates.
5. **Recruiter Performance & Scheduler**: KPI tracker per recruiter and an interactive simulated Airflow DAG pipeline executor with logs.
6. **Candidate Ranking & AI Predictor**: Interactive portal that recalculates candidates' rankings based on customizable weights and runs a prediction model to assess a candidate's likelihood of getting hired.
