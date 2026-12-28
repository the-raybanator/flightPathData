# ADS-B Flight Data Compiler

Downloads one day of flight history from [adsb.lol](https://www.adsb.lol), pulls out one aircraft, and saves its track as a CSV. Built for a Math IA on parabolic flight.

## Requirements

- Windows 10 (1803 or later) or Windows 11, which include `curl.exe`
- Python 3.12 (`compiler.py` uses only the standard library)
- Several GB of free disk space per day downloaded

## Usage

Run it from the folder that contains `compiler.py`, because data is saved in `data/` under the current folder.

```
python compiler.py
```

Enter the year, month and day (dates are in **UTC**), then the aircraft's 6-character hex code. Upper or lower case both work.

## Finding a hex code by registration

If you don't know the hex code, leave it blank. The script also offers this search if the hex you enter is not in that day's data.

```
Enter the date in numbers, to get flight data:
Year: 2026
Month: 7
Day: 27
If you don't know the code, leave it blank
ENTER PLANE HEX CODE:
[OPTIONAL] Try finding HEX code by registration code
Proceed? (y/n): y
Attempting to find hex using registration code...
Enter registration code: f-wulr
Checked 1000 aircrafts...
Checked 2000 aircrafts...
...
```

- The search opens every aircraft's file, so it can take several minutes. The counter counts aircraft files, not individual flights.
- When it finds a match, it prints the hex code and writes that aircraft's CSV. Note the code down to skip the search next time.
- Press Ctrl + C to cancel.

## What it does

1. If the day has not been downloaded, fetches its archive parts into `data/YYYYMMDD/`.
2. Creates a `done` file there, so the day is not downloaded again.
3. Reads the `.aa` and `.ab` parts as one archive and finds the aircraft's trace.
4. Writes `data/YYYYMMDD/<hex>/<hex>.csv`.

## Mapping a flight (`visuals.py`)

Run `compiler.py` first, then, from the same folder:

```
pip install pandas numpy
python visuals.py
```

Enter the same year, month, day and hex code. The hex cannot be left blank here.

It saves two files next to the CSV, in `data/YYYYMMDD/<hex>/`:

| File | Use |
|---|---|
| `route.kml` | The route with GPS altitude. Import it into [Google Earth](https://earth.google.com) |
| `animation.html` | A map with a dot you move along the route. Opens in your browser automatically |

In the map, drag the slider (left is the start, right is the end) or press the left and right arrow keys to move 10 points at a time. It stops at both ends. Change `STEP_SIZE` in the script to move faster or slower. The map needs an internet connection.

- Longitudes are unwrapped in the map, so Pacific crossings draw the short way. `route.kml` uses the original longitudes.
- Long straight stretches usually mean missing data, not the real path.
- If there were several flights that day, they are all joined into one route.

## Known limitations

- Only `.aa` and `.ab` are read. A third part (`.ac`) is downloaded but ignored, and days with only `.aa` will fail.
- Running the same aircraft and date twice fails with `FileExistsError`. Delete or rename the `<hex>` folder first.
- Only releases ending in `prod-0` are fetched. Some older days use other names, such as `prod-0tmp`.

## CSV columns

| Column | Meaning |
|---|---|
| `utc` | Date and time (UTC) |
| `seconds_after_start` | Seconds since midnight UTC |
| `lat`, `lon` | Position in degrees |
| `alt_ft` | Barometric altitude in feet, or `ground` |
| `gs_kt` | Ground speed in knots (not airspeed) |
| `track_deg` | Direction of travel, clockwise from true north |
| `flags` | Data quality notes, added together: 1 stale position, 2 new leg, 4 vertical speed is GPS-based, 8 altitude is GPS-based |
| `vs_fpm` | Vertical speed in feet per minute |
| `details` | Extra transponder information (JSON), on some rows |
| `source` | How the position was received |
| `geom_alt_ft`, `geom_vs_fpm` | GPS-based altitude and vertical speed |
| `ias_kt`, `roll_deg` | Indicated airspeed and bank angle, often blank |

## Aircraft used

| Aircraft | Hex | Date checked |
|---|---|---|
| Novespace Airbus A310, F-WNOV | `39b5d5` | 2026-09-15 |
| Zero-G Boeing 727, N794AJ | `aac6ea` | 2025-06-07 (release ends in `prod-0tmp`) |

## Troubleshooting

| Message | Likely cause |
|---|---|
| `Could not get .aa for this date` | No release with that name, or no internet connection |
| `unexpected end of data` | A part is missing, incomplete or not being read |
| `Unable to retrieve plane data` | Search declined, or the registration was not found |

## Data source and licence

Flight data from [adsb.lol](https://www.adsb.lol/docs/open-data/historical/), under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit adsb.lol when using it.