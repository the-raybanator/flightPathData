# ADS-B Flight Data Compiler

Downloads one day of flight history from [adsb.lol](https://www.adsb.lol), pulls out one aircraft, and saves its track as a CSV. Built for a Math IA on parabolic flight.

## Requirements

- Windows 10 (1803 or later) or Windows 11, which include `curl.exe`
- Python 3.12 (`compiler.py` uses only the standard library)
- Several GB of free disk space per day downloaded

## Usage

```
python compiler.py
```

Enter the year, month and day (dates are in **UTC**), then the aircraft's 6-character hex code.

## Finding a hex code by registration

If you don't know the hex code, press Enter at the hex prompt (or enter one that isn't found). The script then offers to search by registration:

```
Enter the date in numbers, to get flight data:
Year: 2026
Month: 7
Day: 27
ENTER PLANE HEX CODE:
trace_full_.json is not in this archive
[OPTIONAL] Try finding HEX code by registration code
Proceed? (y/n): y
Attempting to find hex using registration code...
Enter registration code: f-wulr
Checked 1000 flights...
Checked 2000 flights...
...
```

- The registration can be typed in upper or lower case.
- The search opens every aircraft's file, so it can take several minutes. The counter shows it is still running (it counts aircraft files, not individual flights).
- When it finds a match, it prints the hex code. Note it down and enter it directly next time.
- Press Ctrl + C to cancel.
- If nothing is found, check the date and the registration.

## What it does

1. Downloads that day's archive parts (`.tar.aa`, `.tar.ab`, and sometimes `.tar.ac`) into `data/YYYYMMDD/`.
2. Creates a `done` file there, so the day is not downloaded again.
3. Reads the parts as one archive and finds `trace_full_<hex>.json`.
4. Writes `<hex>.csv` into the same folder.

## Aircraft used

| Aircraft | Hex | Date checked |
|---|---|---|
| Novespace Airbus A310, F-WNOV | `39b5d5` | 2026-09-15 |
| Zero-G Boeing 727, N794AJ | `aac6ea` | 2025-06-07 |

The 2025-06-07 release name ends in `prod-0tmp`, so the script's default name (`prod-0`) will not find it.

## Main CSV columns

| Column | Meaning |
|---|---|
| `utc` | Date and time (UTC) |
| `seconds_after_start` | Seconds since midnight UTC |
| `lat`, `lon` | Position in degrees |
| `alt_ft` | Barometric altitude in feet, or `ground` |
| `gs_kt` | Ground speed in knots (not airspeed) |
| `track_deg` | Direction of travel, clockwise from true north |
| `vs_fpm` | Vertical speed in feet per minute |
| `flags` | Data quality notes, added together: 1 stale position, 2 new leg, 4 vertical speed is GPS-based, 8 altitude is GPS-based |

## Optional scripts

Both need extra packages: `pip install pandas numpy`

- `animate.py` shows the route on a map with a slider and arrow keys. Set `CSV` to your file's path. Needs an internet connection.
- `find_parabolas.py` fits zero-g parabolas. Set the input filename, and change `df.t_s.values` to `df.seconds_after_start.values` to use this compiler's CSV.

## Troubleshooting

| Message | Likely cause |
|---|---|
| `curl: (22) ... 404` on `.ac` or `.ad` | Normal: there are no more parts |
| `404` on `.aa` | No release with that name for that date |
| `unexpected end of data` | A part is missing or incomplete: delete that date's folder and run again |
| `trace_full_<hex>.json is not in this archive` | No data for that aircraft that day, or a wrong hex code |

## Data source and licence

Flight data from [adsb.lol](https://www.adsb.lol/docs/open-data/historical/), under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Credit adsb.lol when using it.