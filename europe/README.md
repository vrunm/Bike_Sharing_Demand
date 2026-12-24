# Europe bike share demand tracker

**Live app:** https://vrunm-bike-sharing-demand-europeapp-aq6xgf.streamlit.app/

A live map and demand estimate for docked bike sharing in 22 European cities. It uses public feeds that need no account.

## How it works

- `feeds.py` reads each city's [GBFS](https://gbfs.org) feed (London uses the TfL BikePoint API).
- `collect.py` takes two snapshots five minutes apart and counts the bikes that left each station.
- `.github/workflows/collect.yml` runs it on a schedule and writes `history.csv` to the `data` branch, keeping 30 days. The branch holds a
  single commit, replaced on each run, so the repository does not grow.
- `app.py` is a Streamlit app that shows the live stations and the collected history.

The feeds report availability, not rentals, so demand is an estimate. It misses pickups offset by returns at the same
station between the two snapshots, and counts bikes removed by maintenance vans. Some feeds refresh slowly, which can
make short samples noisy.

Only bikes at stations are counted. Some systems also let riders park elsewhere: on 24 December 2026 about half of
Berlin's listed bikes and two thirds of Cologne's were away from a station, so their demand is undercounted and
should not be compared directly with station-only systems.

## Run it

```bash
cd europe
pip install -r requirements.txt
python collect.py history.csv               # takes about five minutes; run in two different hours for a chart
HISTORY=history.csv streamlit run app.py
```

Tests: `pip install pytest && pytest`.

## Deploy

1. Merge to `main`. GitHub runs scheduled workflows from the default branch only.
2. Start the first run under **Actions → collect bike share data → Run workflow**.
3. On [share.streamlit.io](https://share.streamlit.io), create an app from this repository, branch `main`,
   main file `europe/app.py`.

GitHub can delay or skip scheduled runs, and disables schedules in a public repository after 60 days without activity.

## Cities and sources

Checked on 24 December 2026. All 22 had a working feed. Licences are what the feed itself declares; where it declares
none, check the operator's terms before reusing the data beyond this project.

| City | System | Source | Licence declared in feed |
|---|---|---|---|
| Antwerp | Velo | smartbike.com | none |
| Barcelona | Bicing | publicbikesystem.net | none |
| Berlin | nextbike | nextbike.net | CC0-1.0 |
| Bilbao | Bilbao Bizi | publicbikesystem.net | none |
| Bordeaux | Le Vélo (TBM) | Bordeaux Métropole | none |
| Brussels | Villo | JCDecaux | Licence Ouverte |
| Budapest | Bubi | urbansharing.com | none |
| Cologne | KVB Rad | nextbike.net | CC0-1.0 |
| Dublin | dublinbikes | JCDecaux | Licence Ouverte |
| Ljubljana | BicikeLJ | JCDecaux | Licence Ouverte |
| London | Santander Cycles | [TfL Unified API](https://api.tfl.gov.uk) | none (see TfL open data terms) |
| Luxembourg | Vel'OH! | JCDecaux | Licence Ouverte |
| Lyon | Vélo'v | JCDecaux | Licence Ouverte |
| Madrid | BiciMAD | publicbikesystem.net | none |
| Marseille | levélo | fifteen.eu | ODbL-1.0 |
| Milan | BikeMi | urbansharing.com | none |
| Paris | Vélib' Métropole | smovengo.cloud | none |
| Seville | Sevici | JCDecaux | Licence Ouverte |
| Toulouse | VélÔToulouse | JCDecaux | Licence Ouverte |
| Valencia | Valenbisi | JCDecaux | Licence Ouverte |
| Vienna | WienMobil Rad | nextbike.net | CC0-1.0 |
| Wroclaw | WRM | nextbike.net | CC0-1.0 |

Feed addresses come from the [MobilityData GBFS catalogue](https://github.com/MobilityData/gbfs/blob/master/systems.csv).

Left out for now: Helsinki, Bergen and Trondheim showed no bikes, and Oslo showed no movement, on the check date.
The likely reason is a seasonal or holiday closure, which I have not confirmed. To add a city, add one line to
`CITIES` in `feeds.py`.
