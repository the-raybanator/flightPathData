from pyopensky.trino import Trino

trino = Trino()
df = trino.history(
    start="2025-06-07 17:00",   # UTC (10:00 PDT)
    stop="2025-06-07 18:45",
    icao24="aac6ea",
)

if df is None:
    print("No data found")
else:
    print(df.columns)   # check names and units before using them
    df.to_csv("flight.csv", index=False)