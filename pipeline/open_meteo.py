"""Ask Open-Meteo's archive for weather history, retrying when it stalls.

Open-Meteo normally answers in a few seconds but sometimes stalls (seven failed
refreshes, 23-26 December 2026, each after one 300-second wait). Give up on a
stalled request sooner and ask again, pausing longer each time. If every
attempt fails, the error still stops the refresh.
"""

import sys
import time

import requests

ARCHIVE = "https://archive-api.open-meteo.com/v1/archive"
TIMEOUT = 60
PAUSES = (15, 30, 60, 120)  # seconds between the five attempts


def get_archive(params):
    for attempt in range(len(PAUSES) + 1):
        try:
            r = requests.get(ARCHIVE, params=params, timeout=TIMEOUT)
            r.raise_for_status()
            return r.json()
        except (requests.RequestException, ValueError) as e:
            if attempt == len(PAUSES):
                raise
            print(f"    retry {attempt + 1} after {e}", file=sys.stderr)
            time.sleep(PAUSES[attempt])
