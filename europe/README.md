# Europe bike share demand tracker

**Live app:** https://vrunm-bike-sharing-demand-europeapp-aq6xgf.streamlit.app/

A live map and demand estimate for docked bike sharing in 82 European cities. It uses public feeds that need no account.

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

Checked on 24 and 26 December 2026. All 82 returned stations when added. Licences are what the feed itself declares; where it declares
none, check the operator's terms before reusing the data beyond this project.

| City | System | Source | Licence declared in feed |
|---|---|---|---|
| A Coruña | Bicicoruña | publicbikesystem.net | none |
| Aarhus | Donkey Republic | Donkey Republic | CC0-1.0 |
| Amiens | Velam | JCDecaux | Licence Ouverte |
| Amsterdam | Donkey Republic | Donkey Republic | CC0-1.0 |
| Antwerp | Velo | smartbike.com | none |
| Avignon | Vélopop | fifteen.eu | ODbL-1.0 |
| Barcelona | Bicing | publicbikesystem.net | none |
| Belfast | Beryl | Beryl | CDLA-Permissive-2.0 |
| Bergamo | nextbike | nextbike | CC0-1.0 |
| Berlin | nextbike | nextbike.net | CC0-1.0 |
| Besançon | VéloCité | JCDecaux | Licence Ouverte |
| Bielefeld | nextbike | nextbike | CC0-1.0 |
| Bilbao | Bilbao Bizi | publicbikesystem.net | none |
| Bonn | welo | nextbike | CC0-1.0 |
| Bordeaux | Le Vélo (TBM) | Bordeaux Métropole | none |
| Bratislava | nextbike | nextbike | CC0-1.0 |
| Bremen | Bre.Bike | nextbike | CC0-1.0 |
| Brighton | Beryl | Beryl | CDLA-Permissive-2.0 |
| Brno | nextbike | nextbike | CC0-1.0 |
| Brussels | Villo | JCDecaux | Licence Ouverte |
| Budapest | Bubi | urbansharing.com | none |
| Caen | Twisto Vélolib | fifteen.eu | ODbL-1.0 |
| Clermont-Ferrand | C-Vélo | publicbikesystem.net | none |
| Cologne | KVB Rad | nextbike.net | CC0-1.0 |
| Copenhagen | Donkey Republic | Donkey Republic | CC0-1.0 |
| Dresden | MOBIbike | nextbike | CC0-1.0 |
| Dublin | dublinbikes | JCDecaux | Licence Ouverte |
| Düsseldorf | nextbike | nextbike | CC0-1.0 |
| Freiburg | Frelo | nextbike | CC0-1.0 |
| Gdansk | MEVO | urbansharing.com | none |
| Geneva | Donkey Republic | Donkey Republic | CC0-1.0 |
| Ghent | Donkey Republic | Donkey Republic | CC0-1.0 |
| Gothenburg | Styr & Ställ | nextbike | CC0-1.0 |
| Hanover | Donkey Republic | Donkey Republic | CC0-1.0 |
| Innsbruck | nextbike | nextbike | CC0-1.0 |
| Karlsruhe | nextbike | nextbike | CC0-1.0 |
| Kassel | nextbike | nextbike | CC0-1.0 |
| Katowice | Metrorower | nextbike | CC0-1.0 |
| Kiel | Donkey Republic | Donkey Republic | CC0-1.0 |
| Las Palmas | moxsi | nextbike | CC0-1.0 |
| Leeds | Beryl | Beryl | CDLA-Permissive-2.0 |
| Leipzig | nextbike | nextbike | CC0-1.0 |
| Lille | V'Lille | ilevia.fr | none |
| Linz | nextbike | nextbike | CC0-1.0 |
| Ljubljana | BicikeLJ | JCDecaux | Licence Ouverte |
| London | Santander Cycles | [TfL Unified API](https://api.tfl.gov.uk) | none (see TfL open data terms) |
| Luxembourg | Vel'OH! | JCDecaux | Licence Ouverte |
| Lyon | Vélo'v | JCDecaux | Licence Ouverte |
| Madrid | BiciMAD | publicbikesystem.net | none |
| Mainz | nextbike | nextbike | CC0-1.0 |
| Manchester | Beryl | Beryl | CDLA-Permissive-2.0 |
| Mannheim-Heidelberg | VRNnextbike | nextbike | CC0-1.0 |
| Maribor | MBajk | JCDecaux | Licence Ouverte |
| Marseille | levélo | fifteen.eu | ODbL-1.0 |
| Metz | GraouLib' | fifteen.eu | ODbL-1.0 |
| Milan | BikeMi | urbansharing.com | none |
| Monaco | MonaBike | publicbikesystem.net | none |
| Mulhouse | VéloCité | nextbike | CC0-1.0 |
| Munich | MyRadl | nextbike | CC0-1.0 |
| Nancy | VélOstan'lib | JCDecaux | Licence Ouverte |
| Nuremberg | VAG_Rad | nextbike | CC0-1.0 |
| Ostrava | nextbike | nextbike | CC0-1.0 |
| Oslo | Oslo Bysykkel | urbansharing.com | none |
| Palma | BiciPalma | nextbike | CC0-1.0 |
| Paris | Vélib' Métropole | smovengo.cloud | none |
| Prague | nextbike | nextbike | CC0-1.0 |
| Rennes | LE vélo STAR | opendatasoft.com | none |
| Rouen | Lovélo | urbansharing.com | none |
| San Sebastián | Dbizi | publicbikesystem.net | none |
| Santander | TUeBICI | nextbike | CC0-1.0 |
| Sarajevo | nextbike | nextbike | CC0-1.0 |
| Seville | Sevici | JCDecaux | Licence Ouverte |
| Split | nextbike | nextbike | CC0-1.0 |
| Strasbourg | Vélhop | nextbike | CC0-1.0 |
| Toulouse | VélÔToulouse | JCDecaux | Licence Ouverte |
| Valencia | Valenbisi | JCDecaux | Licence Ouverte |
| Verona | Verona Bike | urbansharing.com | none |
| Vienna | WienMobil Rad | nextbike.net | CC0-1.0 |
| Wiesbaden | nextbike | nextbike | CC0-1.0 |
| Wroclaw | WRM | nextbike.net | CC0-1.0 |
| Zagreb | Bajs | nextbike | CC0-1.0 |
| Zaragoza | Bizi | publicbikesystem.net | none |

Feed addresses come from the [MobilityData GBFS catalogue](https://github.com/MobilityData/gbfs/blob/master/systems.csv).

Some systems close overnight, such as Dublin and A Coruña, and show "feed unavailable" while closed.

Left out for now, from checks on 24 and 26 December 2026:

- Few or no bikes: Helsinki, Turku, Riga, Bergen, Trondheim, Málaga, Montpellier, Nantes, Rotterdam, Utrecht, Malmö
  and Reykjavik. The reason may be a seasonal or holiday closure, which I have not confirmed.
- Feed not working: Vilnius and Basel had stopped updating; Stuttgart and Warsaw returned "not found".
- Needs a key: Hamburg.
- Covers a whole country: the nextbike Cyprus feed, which includes Nicosia and Limassol.
- No docked system found in the catalogue, so no feed was tried: Rome, Lisbon and Athens, among others.

To add a city, add one line to
`CITIES` in `feeds.py`.
