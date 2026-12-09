# Armagh weather analysis

[Portfolio case study](https://jamieparr.dev/projects/armagh-weather-analysis/)

[![Verify weather analysis](https://github.com/JamieP-205/armagh-weather-analysis/actions/workflows/verify.yml/badge.svg)](https://github.com/JamieP-205/armagh-weather-analysis/actions/workflows/verify.yml)

Temperature, rainfall, sunshine and frost records from Armagh Observatory, analysed in Excel and Python. The project includes my SRC Newry Big Data and Business Analytics workbook, charts, CSV files and a browser report.

I did the original analysis in Excel for my Level 3 coursework at SRC Newry. The Python analysis and browser report were added for the public version. It was uploaded here in November 2026, so the commit history starts then.

![Armagh annual observations](reports/overview.png)

## Explore

- [Browser report](https://jamiep-205.github.io/armagh-weather-analysis/reports/): charts, coverage table and data downloads.
- [Excel coursework workbook](workbook/armagh-analysis.xlsx): ten sheets and 32 charts.
- [Monthly observations](reports/monthly.csv) and [annual summaries](reports/annual.csv).
- [Analysis code](analyze.py) and [tests](test_analysis.py).

The dataset contains **2,028 monthly rows from January 1853 to December 2021**. It uses the data saved for the coursework.

## Method

- Missing markers are kept as unavailable values, separate from real zeros.
- Estimated readings, sunshine-sensor flags and provisional months remain identifiable in the CSV.
- Annual figures require twelve available months for each measure.
- Temperature means are weighted by calendar days. Rainfall, sunshine and frost days are summed.

The Excel workbook replaces missing readings with zero. The Python code keeps them as missing, so the two sets of results differ where data is unavailable.

Each temperature series and the frost series has 147 missing months. Rainfall has one and sunshine has 928. Twelve months are provisional. Check the coverage table before comparing periods.

## Run

Python 3.10 or later:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe analyze.py
```

Open `reports/index.html`. Ten tests cover missing versus zero, measurement flags, invalid tokens, duplicate months, incomplete years, provisional readings, leap-year weighting, per-measure completeness and two annual values from the real dataset.

## Data source

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/). Source: [Met Office historic station data](https://www.metoffice.gov.uk/research/climate/maps-and-data/historic-station-data), Armagh. Crown copyright. See [licensing information](https://www.metoffice.gov.uk/policies/legal).

## Licence

The code is under the [MIT licence](LICENSE). The weather data is Crown copyright and stays under the Open Government Licence above.
