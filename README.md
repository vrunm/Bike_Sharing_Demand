# Bike Sharing Demand

Live station availability and demand estimates for docked bike sharing in 22 European cities, with an exploratory
analysis of rentals in Washington, D.C.

**[Open the live app](https://vrunm-bike-sharing-demand-europeapp-aq6xgf.streamlit.app/)**

## Features

- **Live station map** for the selected city, showing which stations are empty or running low.
- **City comparison** of stations, bikes docked, share of empty stations and recent pickup rate.
- **Demand history** by hour, built from the last 30 days of collected samples.
- **Open sources:** public [GBFS](https://gbfs.org) feeds and the TfL BikePoint API, none of which needs an account.

## How it works

1. A scheduled GitHub Actions workflow takes two snapshots of every city five minutes apart.
2. It counts the bikes that left each station and appends the result to `history.csv` on the `data` branch.
3. The Streamlit app combines that history with the current feeds.

The feeds report availability, not rentals, so **demand is an estimate**. It misses pickups offset by returns at the
same station and counts bikes removed by maintenance vans. Bikes parked away from stations are not counted. GitHub
can delay or skip scheduled runs, so the history has gaps.

## Run locally

```bash
git clone https://github.com/vrunm/Bike_Sharing_Demand.git
cd Bike_Sharing_Demand/europe
pip install -r requirements.txt
streamlit run app.py
```

Run the tests from the same directory with `pip install pytest && pytest`.

See [europe/README.md](europe/README.md) for deployment, the city list, data sources and licences.
Powered by TfL Open Data.

## Project layout

| Path | Contents |
|---|---|
| [`europe/`](europe/) | Streamlit app, feed readers, collector and tests |
| [`.github/workflows/collect.yml`](.github/workflows/collect.yml) | Scheduled data collection |
| [`bike_sharing_demand(mse).ipynb`](bike_sharing_demand%28mse%29.ipynb) | Washington, D.C. analysis |
| `train.csv`, `test.csv` | Washington, D.C. data |
| [`plots/`](plots/) | Charts from the analysis |

## Washington, D.C. analysis

A separate study of hourly Capital Bikeshare rentals with weather data from 2011 and 2012. The live app does not use
it or its models.

![Average rentals by hour of the day](plots/user_count_hourly.png)

- Rentals peak at 08:00 and at 17:00 to 18:00, matching commuting hours.
- June has the highest average hourly rentals, and January the lowest.
- Average rentals rise with temperature up to about 30 to 35 °C.

![Total rentals by month in 2012](plots/monthly_count_2012.png)

The notebook also contains baseline regression experiments using only season and weather. These inputs do not explain
hourly demand well, so the models are not suitable for forecasting.
