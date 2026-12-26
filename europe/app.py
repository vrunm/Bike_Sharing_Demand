"""Live bike share tracker for European cities."""
import os
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

import pandas as pd
import streamlit as st

from feeds import CITIES, snapshot

HISTORY = os.environ.get(
    "HISTORY", "https://raw.githubusercontent.com/vrunm/Bike_Sharing_Demand/data/history.csv")

st.set_page_config(page_title="Europe bike share demand", page_icon="🚲", layout="wide")


@st.cache_data(ttl=120, show_spinner=False)
def live(city):
    return snapshot(city), pd.Timestamp.now("UTC")


@st.cache_data(ttl=300, show_spinner=False)
def history():
    try:
        h = pd.read_csv(HISTORY, parse_dates=["time"])
    except OSError:  # no history published yet
        return pd.DataFrame({"time": pd.Series(dtype="datetime64[ns, UTC]"), "city": [], "rate": []})
    # Per 100 stations, so large and small systems can be compared.
    return h.assign(rate=h.pickups * 60 / h.minutes / h.stations * 100)


def try_live(city):
    try:
        return live(city)
    except Exception as error:  # third-party feeds fail in many ways
        return error


def overview(h):
    with ThreadPoolExecutor(20) as pool:
        results = dict(zip(CITIES, pool.map(try_live, CITIES)))
    recent = h[h.time > pd.Timestamp.now("UTC") - timedelta(hours=3)] if len(h) else h
    rate = recent.groupby("city")["rate"].mean()
    rows = []
    for city, result in results.items():
        if isinstance(result, Exception):
            rows.append(dict(City=city, Status="feed unavailable"))
            continue
        stations = result[0].values()
        rows.append({"City": city, "Status": "live", "Stations": len(stations),
                     "Bikes docked": sum(s[3] for s in stations),
                     "Empty stations %": round(100 * sum(s[3] == 0 for s in stations) / len(stations)),
                     "Pickups/h per 100 stations (last 3 h)": rate.get(city)})
    table = pd.DataFrame(rows)
    st.dataframe(table, hide_index=True, width="stretch",
                 column_config={"Pickups/h per 100 stations (last 3 h)": st.column_config.NumberColumn(format="%.0f")})


def city_view(city, h):
    result = try_live(city)
    if isinstance(result, Exception):
        st.error(f"The {city} feed is unavailable right now ({type(result).__name__}).")
    else:
        stations, fetched = result
        s = pd.DataFrame(stations.values(), columns=["name", "lat", "lon", "bikes"])
        a, b, c = st.columns(3)
        a.metric("Bikes docked", f"{s.bikes.sum():,}")
        b.metric("Stations renting", f"{len(s):,}")
        c.metric("Empty stations", int((s.bikes == 0).sum()))
        s["colour"] = ["#c83232" if n == 0 else "#e6a000" if n < 5 else "#1e8c46" for n in s.bikes]
        st.map(s, color="colour", size=40)
        st.caption(f"Green: 5 or more bikes. Amber: 1 to 4. Red: none. "
                   f"Fetched {fetched.tz_convert(CITIES[city][0]):%H:%M} local time.")

    st.subheader("Estimated demand")
    mine = h[h.city == city]
    local = mine.time.dt.tz_convert(CITIES[city][0]).dt.tz_localize(None)
    hourly = mine.set_index(local)["rate"].resample("h").mean()  # hours with no data stay as gaps
    if hourly.count() < 2:  # a line needs two points
        st.info("Collecting data. The chart appears once there are samples from two different hours.")
        return
    st.line_chart(hourly, x_label="local time", y_label="pickups per hour per 100 stations")
    st.caption(f"Last sample {local.max():%d %b %H:%M} local time.")


@st.fragment(run_every="2min")
def dashboard():
    h = history()
    table = st.container()  # sits on top but is filled last: it waits for every feed
    city = st.selectbox("City", CITIES, index=list(CITIES).index("London"))
    st.subheader(f"{city} now")
    city_view(city, h)
    with table:
        st.subheader("All cities")
        with st.spinner("Reading every city's feed..."):
            overview(h)


st.title("🚲 Europe bike share demand")
st.caption(
    "Demand is estimated from bikes leaving stations between two snapshots a few minutes apart. It misses pickups "
    "offset by returns at the same station, and counts bikes removed by maintenance vans.")
dashboard()
st.caption("Data: operators' public GBFS feeds and TfL Open Data. Powered by TfL Open Data. See the README for sources and licences.")
