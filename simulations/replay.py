"""Astha cyclone replay and 10-year rain-tank simulation (Python version of replay.js).

Weather: Open-Meteo Historical Weather API (ERA5 / ERA5-Land reanalysis) for the site cell.
Run: python replay.py   (needs internet; standard library only)
Output should match replay_results.json.
"""
import json, urllib.request

BASE = ("https://archive-api.open-meteo.com/v1/archive?latitude=22.30&longitude=91.78"
        "&timezone=Asia%2FDhaka")
EVENTS = {"Remal": ("2024-05-25", "2024-05-29"), "Hamoon": ("2023-10-23", "2023-10-27"),
          "Mocha": ("2023-05-12", "2023-05-16"), "Sitrang": ("2022-10-23", "2022-10-27")}
# Design inputs (Sustainability Metrics report)
KWP, F = 1701, 0.475          # kWp of PV; kWh per kWp per kWh/m2 of GHI
LOAD, CAP = 197, 16900        # shelter essential load kW; battery kWh delivered
ROOF, RC = 2282, 0.9          # catchment m2; runoff coefficient
POP, HYG, DRK = 22883, 229, 114  # people; hygiene m3/day from the rain tank; drinking m3/day


def get(url):
    with urllib.request.urlopen(url, timeout=60) as r:
        return json.load(r)


def cyclone(start, end):
    h = get(BASE + f"&start_date={start}&end_date={end}"
            "&hourly=shortwave_radiation,precipitation,wind_speed_100m,wind_gusts_10m")["hourly"]
    n = len(h["time"])
    ig = max(range(n), key=lambda i: h["wind_gusts_10m"][i])
    a = max(0, ig - 24); b = min(n, a + 72)   # shelter full from 24 h before the peak gust, for 72 h
    E = min_e = CAP; pv = rain = short = 0.0; tank = 300.0
    for i in range(a, b):
        p = KWP * h["shortwave_radiation"][i] / 1000 * F
        pv += p; E = min(CAP, E - LOAD + p); min_e = min(min_e, E)
        tank += h["precipitation"][i] / 1000 * ROOF * RC; rain += h["precipitation"][i]
        u = HYG / 24
        if tank >= u: tank -= u
        else: short += u - tank; tank = 0
    hrs = b - a
    lpd = ((HYG * hrs / 24 - short) + DRK * hrs / 24) * 1000 / POP / (hrs / 24)
    return dict(peak_gust_ms=h["wind_gusts_10m"][ig] / 3.6, pv72_kwh=pv, rain72_mm=rain,
                soc_min=min_e / CAP, soc_end=E / CAP, water_L_per_person_day=lpd)


def rain_tank():
    d = get(BASE + "&start_date=2015-01-01&end_date=2024-12-31"
            "&daily=precipitation_sum,shortwave_radiation_sum")["daily"]
    t, sup, P = 300.0, 0.0, 0.0
    for p in d["precipitation_sum"]:
        p = p or 0; P += p
        t = min(300, t + p / 1000 * ROOF * RC)
        u = min(68.6, t); t -= u; sup += u
    return dict(rain_mm_yr=P / 10, supplied_m3_yr=sup / 10, share_of_25056=sup / 10 / 25056)


if __name__ == "__main__":
    R = {k: cyclone(*v) for k, v in EVENTS.items()}
    R["tank"] = rain_tank()
    print(json.dumps(R, indent=1))
