"""Station feeds for European cities, read the same way by the collector and the app."""
import time
from datetime import datetime
from statistics import median

import requests

TFL = "https://api.tfl.gov.uk/BikePoint"  # London publishes its own format, not GBFS
NEXTBIKE = "https://gbfs.nextbike.net/maps/gbfs/v2/nextbike_{}/gbfs.json"
JCDECAUX = "https://api.cyclocity.fr/contracts/{}/gbfs/v3/gbfs.json"
BSM = "https://{}.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json"
BERYL = "https://beryl-gbfs-production.web.app/v2_2/{}/gbfs.json"
DONKEY = "https://stables.donkey.bike/api/public/gbfs/3.0/donkey_{}/gbfs.json"
FIFTEEN = "https://gbfs.{}.fifteen.eu/gbfs/3.0/{}/en/gbfs.json"
URBAN = "https://gbfs.urbansharing.com/{}/gbfs.json"

# city: (timezone, feed)
CITIES = {
    "A Coruña": ("Europe/Madrid", BSM.format("acoruna")),
    "Aarhus": ("Europe/Copenhagen", DONKEY.format("aarhus")),
    "Amiens": ("Europe/Paris", JCDECAUX.format("amiens")),
    "Amsterdam": ("Europe/Amsterdam", DONKEY.format("am")),
    "Antwerp": ("Europe/Brussels", "https://gbfs.smartbike.com/antwerp/1.0/gbfs.json"),
    "Avignon": ("Europe/Paris", FIFTEEN.format("partners", "avignon")),
    "Barcelona": ("Europe/Madrid", BSM.format("barcelona")),
    "Belfast": ("Europe/London", BERYL.format("Belfast")),
    "Bergamo": ("Europe/Rome", NEXTBIKE.format("ib")),
    "Berlin": ("Europe/Berlin", NEXTBIKE.format("bn")),
    "Besançon": ("Europe/Paris", JCDECAUX.format("besancon")),
    "Bielefeld": ("Europe/Berlin", NEXTBIKE.format("dg")),
    "Bilbao": ("Europe/Madrid", BSM.format("bilbao")),
    "Bonn": ("Europe/Berlin", NEXTBIKE.format("wa")),
    "Bordeaux": ("Europe/Paris", "https://bdx.mecatran.com/utw/ws/gbfs/bordeaux/v3/gbfs.json"
                 "?apiKey=opendata-bordeaux-metropole-flux-gtfs-rt"),  # public key from the GBFS catalogue
    "Bratislava": ("Europe/Bratislava", NEXTBIKE.format("bi")),
    "Bremen": ("Europe/Berlin", NEXTBIKE.format("bq")),
    "Brighton": ("Europe/London", BERYL.format("Brighton")),
    "Brno": ("Europe/Prague", NEXTBIKE.format("te")),
    "Brussels": ("Europe/Brussels", JCDECAUX.format("bruxelles")),
    "Budapest": ("Europe/Budapest", "https://gbfs.urbansharing.com/molbubi.hu/gbfs.json"),
    "Caen": ("Europe/Paris", FIFTEEN.format("partners", "caen")),
    "Clermont-Ferrand": ("Europe/Paris", BSM.format("clermontferrand")),
    "Cologne": ("Europe/Berlin", NEXTBIKE.format("kg")),
    "Copenhagen": ("Europe/Copenhagen", DONKEY.format("copenhagen")),
    "Dresden": ("Europe/Berlin", NEXTBIKE.format("dx")),
    "Dublin": ("Europe/Dublin", JCDECAUX.format("dublin")),
    "Düsseldorf": ("Europe/Berlin", NEXTBIKE.format("dd")),
    "Freiburg": ("Europe/Berlin", NEXTBIKE.format("df")),
    "Gdansk": ("Europe/Warsaw", URBAN.format("rowermevo.pl")),
    "Geneva": ("Europe/Zurich", DONKEY.format("ge")),
    "Ghent": ("Europe/Brussels", DONKEY.format("gh")),
    "Gothenburg": ("Europe/Stockholm", NEXTBIKE.format("zg")),
    "Hanover": ("Europe/Berlin", DONKEY.format("hannover")),
    "Innsbruck": ("Europe/Vienna", NEXTBIKE.format("si")),
    "Karlsruhe": ("Europe/Berlin", NEXTBIKE.format("fg")),
    "Kassel": ("Europe/Berlin", NEXTBIKE.format("dk")),
    "Katowice": ("Europe/Warsaw", NEXTBIKE.format("zz")),
    "Kiel": ("Europe/Berlin", DONKEY.format("kiel")),
    "Las Palmas": ("Atlantic/Canary", NEXTBIKE.format("el")),
    "Leeds": ("Europe/London", BERYL.format("Leeds")),
    "Leipzig": ("Europe/Berlin", NEXTBIKE.format("le")),
    "Lille": ("Europe/Paris", "https://media.ilevia.fr/opendata/gbfs.json"),
    "Linz": ("Europe/Vienna", NEXTBIKE.format("al")),
    "Ljubljana": ("Europe/Ljubljana", JCDECAUX.format("ljubljana")),
    "London": ("Europe/London", TFL),
    "Luxembourg": ("Europe/Luxembourg", JCDECAUX.format("luxembourg")),
    "Lyon": ("Europe/Paris", JCDECAUX.format("lyon")),
    "Madrid": ("Europe/Madrid", BSM.format("madrid")),
    "Mainz": ("Europe/Berlin", NEXTBIKE.format("mz")),
    "Manchester": ("Europe/London", BERYL.format("Greater_Manchester")),
    "Mannheim-Heidelberg": ("Europe/Berlin", NEXTBIKE.format("vn")),
    "Maribor": ("Europe/Ljubljana", JCDECAUX.format("maribor")),
    "Marseille": ("Europe/Paris", "https://gbfs.omega.fifteen.eu/gbfs/3.0/marseille/en/gbfs.json"),
    "Metz": ("Europe/Paris", FIFTEEN.format("graoulib", "metz")),
    "Milan": ("Europe/Rome", "https://gbfs.urbansharing.com/bikemi.com/gbfs.json"),
    "Monaco": ("Europe/Monaco", BSM.format("monaco")),
    "Mulhouse": ("Europe/Paris", NEXTBIKE.format("af")),
    "Munich": ("Europe/Berlin", NEXTBIKE.format("ml")),
    "Nancy": ("Europe/Paris", JCDECAUX.format("nancy")),
    "Nuremberg": ("Europe/Berlin", NEXTBIKE.format("dv")),
    "Ostrava": ("Europe/Prague", NEXTBIKE.format("to")),
    "Oslo": ("Europe/Oslo", URBAN.format("oslobysykkel.no")),
    "Palma": ("Europe/Madrid", NEXTBIKE.format("ea")),
    "Paris": ("Europe/Paris", "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/gbfs.json"),
    "Prague": ("Europe/Prague", NEXTBIKE.format("tg")),
    "Rennes": ("Europe/Paris", "https://eu.ftp.opendatasoft.com/star/gbfs/gbfs.json"),
    "Rouen": ("Europe/Paris", URBAN.format("lovelolibreservice.fr")),
    "San Sebastián": ("Europe/Madrid", BSM.format("sansebastian")),
    "Santander": ("Europe/Madrid", NEXTBIKE.format("ek")),
    "Sarajevo": ("Europe/Sarajevo", NEXTBIKE.format("ba")),
    "Seville": ("Europe/Madrid", JCDECAUX.format("seville")),
    "Split": ("Europe/Zagreb", NEXTBIKE.format("gt")),
    "Strasbourg": ("Europe/Paris", NEXTBIKE.format("ae")),
    "Toulouse": ("Europe/Paris", JCDECAUX.format("toulouse")),
    "Valencia": ("Europe/Madrid", JCDECAUX.format("valence")),
    "Verona": ("Europe/Rome", URBAN.format("bikeverona.it")),
    "Vienna": ("Europe/Vienna", NEXTBIKE.format("wr")),
    "Wiesbaden": ("Europe/Berlin", NEXTBIKE.format("wn")),
    "Wroclaw": ("Europe/Warsaw", NEXTBIKE.format("pl")),
    "Zagreb": ("Europe/Zagreb", NEXTBIKE.format("hd")),
    "Zaragoza": ("Europe/Madrid", BSM.format("zaragoza")),
}


def get_json(url):
    # Some operators ask clients to identify themselves.
    r = requests.get(url, headers={"Client-Identifier": "bike-demand-monitor"}, timeout=30)
    r.raise_for_status()
    return r.json()


def snapshot(city):
    """Stations that are renting now: {id: (name, lat, lon, bikes)}."""
    url = CITIES[city][1]
    stations = tfl(get_json(url)) if url == TFL else gbfs(url)
    if not stations:
        raise ValueError("no stations are renting")
    return in_town(stations)


def in_town(stations, max_degrees=1):
    """Drop test and depot entries placed far from the city, such as at (0, 0)."""
    lat = median(s[1] for s in stations.values())
    lon = median(s[2] for s in stations.values())
    return {i: s for i, s in stations.items() if abs(s[1] - lat) < max_degrees and abs(s[2] - lon) < max_degrees}


def tfl(places):
    stations = {}
    for place in places:
        p = {a["key"]: a["value"] for a in place["additionalProperties"]}
        if p.get("Installed") == "true" and p.get("Locked") != "true":
            stations[place["id"]] = (place["commonName"], place["lat"], place["lon"], int(p["NbBikes"]))
    return stations


def gbfs(url):
    data = get_json(url)["data"]
    # Version 3 lists feeds directly, version 2 nests them under a language.
    listing = data.get("feeds") or (data.get("en") or next(iter(data.values())))["feeds"]
    feeds = {f["name"]: f["url"] for f in listing}
    status = get_json(feeds["station_status"])
    check_fresh(status.get("last_updated"))
    info = {s["station_id"]: s for s in get_json(feeds["station_information"])["data"]["stations"]}
    stations = {}
    for s in status["data"]["stations"]:
        i = info.get(s["station_id"])
        if i and s.get("is_installed") and s.get("is_renting"):
            name = i["name"] if isinstance(i["name"], str) else i["name"][0]["text"]
            bikes = s.get("num_vehicles_available", s.get("num_bikes_available", 0))
            stations[s["station_id"]] = (name, i["lat"], i["lon"], bikes)
    return stations


def check_fresh(updated, max_age=3 * 3600):
    """A frozen feed would otherwise be recorded as zero demand."""
    if isinstance(updated, str):
        updated = datetime.fromisoformat(updated.replace("Z", "+00:00")).timestamp()
    if updated and time.time() - updated > max_age:
        raise ValueError("feed has stopped updating")


def pickups(before, after):
    """Bikes that left stations between two snapshots: an estimate of rentals started.

    Only stations present in both count, so a station going offline is not demand.
    """
    return sum(max(before[i][3] - after[i][3], 0) for i in before.keys() & after.keys())
