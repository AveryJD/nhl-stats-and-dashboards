# NHL Stats and Dashboards

## Description
The data and query code behind an interactive NHL stats dashboard: filterable, sortable tables for skaters, goalies, lines and teams, player and team pages, and trend and comparison dashboards. The data collection, modeling, and table building live in the separate [nhl-analytics-pipeline](https://github.com/AveryJD/nhl-analytics-pipeline) project (not currently public, but will be made available soon), which writes the finished CSV tables this project reads. The pages, routes, templates, scripts, and styles live in the [analytics-with-avery-website](https://github.com/AveryJD/analytics-with-avery-website) repo, which installs this package. Started as a final project for a Software Design course at St. Francis Xavier University.

<!-- <p align="center">
  <img src="example_dashboard.png" alt="NHL Stats Dashboard preview" width="70%" />
  <br />
  <em>Example dashboard view.</em>
</p> -->


## Installation
### Prerequisites
* **Python 3.11+**

### Setup
1. **Clone the repository:**

```bash
git clone https://github.com/AveryJD/nhl-stats-and-dashboards.git
cd nhl-stats-and-dashboards
```

2. **Create a data folder in the project root:**

```bash
mkdir data
```

This folder will hold the finished tables (data/stats_and_dashboards_data/), produced by the analytics pipeline project. The project root is found by searching upward for this folder.

3. **Create a virtual environment:**

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

4. **Install the package (and its dependencies):**

```bash
pip install -e .
```

A requirements.txt is also included if it is preferred to install from that directly:

```bash
pip install -r requirements.txt
```


## Usage
Copy the stats_and_dashboards_data folder from the analytics pipeline's data folder into this project's data folder. There is no processing step: the query code reads the tables straight from it (one CSV per table per season), and checks each file's headers as it loads them. To read from somewhere else, set the `STATS_DASHBOARD_DATA_DIR` environment variable.

The tables hold season totals only. Per 60, per game, and per 82 rates, percentages, and percentiles are calculated when queried, in src/stats_dashboard_project/queries/query_functions.py, along with the team scope (team, division, conference), position group, and game filters. The full stat names in the CSV headers are mapped to the short fields the queries use by `EXPORT_FIELDS` in src/stats_dashboard_project/queries/constants.py, which also holds the abbreviated and full column titles the tables can show.

Call functions in src/stats_dashboard_project/database.py to build and read the SQLite copy of the tables:
```python
database.import_stats_dashboard_data()
shots = database.read_shots('2024-2025', '2025-2026')

"""
Parameters:
  Season Start ('YYYY-YYYY')
  Season End ('YYYY-YYYY')
"""
```

The website installs this package as a git dependency, copies the tables into its own data/stats_dashboard_data/ folder, imports them into SQLite on startup (`flask --app app init-db`), and serves the stats pages and dashboards itself.


## License
This project is licensed under the GNU General Public License v3.0. See the LICENSE file for details.


## Disclaimer
This project is for educational and analytical purposes and is not affiliated with the NHL.
