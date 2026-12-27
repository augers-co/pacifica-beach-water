"""Fetch computable covariates: hourly tide predictions (NOAA CO-OPS, SF station)
and hourly rainfall (Open-Meteo ERA5) for the modern era. Cache into pacifica.db.

Tide is deterministic (harmonic predictions), so historical values are exact;
SF Golden Gate phase leads Pacifica by minutes-to-tens-of-minutes — fine for
stage/height classification.
"""

import sqlite3
import sys
import time
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT / "data" / "pacifica.db"
COOPS = "https://api.tidesandcurrents.noaa.gov/api/prod/datagetter"
STATION = "9414131"  # Princeton / Half Moon Bay — open-coast reference station;
# the coast turns 30-65 min before the SF Golden Gate gauge (see inferences.md §6)
FIRST_YEAR = 2000  # tide is deterministic; span the full LM5 record, to the end of this year


def fetch_tide(con):
    frames = []
    for y in range(FIRST_YEAR, pd.Timestamp.now().year + 1):
        r = requests.get(
            COOPS,
            params={
                "product": "predictions", "datum": "MLLW", "units": "metric",
                "time_zone": "lst_ldt", "interval": "h", "format": "json",
                "station": STATION,
                "begin_date": f"{y}0101", "end_date": f"{y}1231",
            },
            timeout=120,
        )
        r.raise_for_status()
        js = r.json()
        df = pd.DataFrame(js["predictions"])
        frames.append(df)
        print(f"  tide {y}: {len(df)} rows")
        time.sleep(1)
    tide = pd.concat(frames, ignore_index=True).rename(columns={"t": "dt", "v": "height_m"})
    tide.to_sql("tide_hourly", con, if_exists="replace", index=False)


# Open-Meteo normally answers in a few seconds but sometimes stalls (seven failed
# refreshes, 23-26 December 2026, each after one 300-second wait). Give up on a
# stalled request sooner and ask again, pausing longer each time. If every
# attempt fails, the error still stops the refresh.
RAIN_TIMEOUT = 60
RAIN_PAUSES = (15, 30, 60, 120)  # seconds between the five attempts


def get_rain_json(params):
    for attempt in range(len(RAIN_PAUSES) + 1):
        try:
            r = requests.get("https://archive-api.open-meteo.com/v1/archive",
                             params=params, timeout=RAIN_TIMEOUT)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            if attempt == len(RAIN_PAUSES):
                raise
            print(f"    retry {attempt + 1} after {e}", file=sys.stderr)
            time.sleep(RAIN_PAUSES[attempt])


def fetch_hourly_rain(con):
    d = get_rain_json(
        {
            "latitude": 37.585, "longitude": -122.47,
            "start_date": "2015-01-01",
            "end_date": pd.Timestamp.now().strftime("%Y-%m-%d"),
            "hourly": "precipitation", "timezone": "America/Los_Angeles",
        }
    )["hourly"]
    df = pd.DataFrame({"dt": d["time"], "precip_mm": d["precipitation"]})
    df.to_sql("rain_hourly", con, if_exists="replace", index=False)
    print(f"  rain_hourly: {len(df)} rows")


def main():
    con = sqlite3.connect(DB)
    print("== tide predictions (CO-OPS hourly) ==")
    fetch_tide(con)
    print("== hourly rain (ERA5) ==")
    fetch_hourly_rain(con)
    con.close()


if __name__ == "__main__":
    main()
