"""Station feeds for European cities, read the same way by the collector and the app."""
import time
from datetime import datetime
from statistics import median

import requests

TFL = "https://api.tfl.gov.uk/BikePoint"  # London publishes its own format, not GBFS
NEXTBIKE = "https://gbfs.nextbike.net/maps/gbfs/v2/nextbike_{}/gbfs.json"
JCDECAUX = "https://api.cyclocity.fr/contracts/{}/gbfs/v3/gbfs.json"
BSM = "https://{}.publicbikesystem.net/customer/gbfs/v3.0/gbfs.json"

# city: (timezone, feed)
CITIES = {
    "Antwerp": ("Europe/Brussels", "https://gbfs.smartbike.com/antwerp/1.0/gbfs.json"),
    "Barcelona": ("Europe/Madrid", BSM.format("barcelona")),
    "Berlin": ("Europe/Berlin", NEXTBIKE.format("bn")),
    "Bilbao": ("Europe/Madrid", BSM.format("bilbao")),
    "Bordeaux": ("Europe/Paris", "https://bdx.mecatran.com/utw/ws/gbfs/bordeaux/v3/gbfs.json"
                 "?apiKey=opendata-bordeaux-metropole-flux-gtfs-rt"),  # public key from the GBFS catalogue
    "Brussels": ("Europe/Brussels", JCDECAUX.format("bruxelles")),
    "Budapest": ("Europe/Budapest", "https://gbfs.urbansharing.com/molbubi.hu/gbfs.json"),
    "Cologne": ("Europe/Berlin", NEXTBIKE.format("kg")),
    "Dublin": ("Europe/Dublin", JCDECAUX.format("dublin")),
    "Ljubljana": ("Europe/Ljubljana", JCDECAUX.format("ljubljana")),
    "London": ("Europe/London", TFL),
    "Luxembourg": ("Europe/Luxembourg", JCDECAUX.format("luxembourg")),
    "Lyon": ("Europe/Paris", JCDECAUX.format("lyon")),
    "Madrid": ("Europe/Madrid", BSM.format("madrid")),
    "Marseille": ("Europe/Paris", "https://gbfs.omega.fifteen.eu/gbfs/3.0/marseille/en/gbfs.json"),
    "Milan": ("Europe/Rome", "https://gbfs.urbansharing.com/bikemi.com/gbfs.json"),
    "Paris": ("Europe/Paris", "https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/gbfs.json"),
    "Seville": ("Europe/Madrid", JCDECAUX.format("seville")),
    "Toulouse": ("Europe/Paris", JCDECAUX.format("toulouse")),
    "Valencia": ("Europe/Madrid", JCDECAUX.format("valence")),
    "Vienna": ("Europe/Vienna", NEXTBIKE.format("wr")),
    "Wroclaw": ("Europe/Warsaw", NEXTBIKE.format("pl")),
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
