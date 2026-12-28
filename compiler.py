import csv
import gzip
import io
import json
import tarfile
from datetime import datetime, timezone
import os
import subprocess
import glob


def fetch_data():
    os.makedirs(path, exist_ok=True)

    # most days end in "prod-0", some older ones in "prod-0tmp"
    for suffix in ("prod-0", "prod-0tmp"):
        date = f"v{year}.{month:02d}.{day:02d}-planes-readsb-{suffix}"
        url = f"https://github.com/adsblol/globe_history_{year}/releases/download/{date}/{date}.tar"

        # -I asks only for the file's headers, nothing is downloaded
        test = subprocess.run(["curl.exe", "-I", "-L", "-f", f"{url}.aa"],
                              capture_output=True)   # hides the output
        if test.returncode == 0:
            break                       # found the right name
        if test.returncode != 22:       # not a "no such file" error
            raise SystemExit("Could not connect, please run again")
    else:
        raise SystemExit("No data found for this date")

    # highly unlikely that there will be more than 4 parts
    # if so, just add on "ae", "af", "ag" .. to the tuple below
    for part in ("aa", "ab", "ac", "ad"):
        check = subprocess.run(["curl.exe", "-I", "-L", "-f", f"{url}.{part}"],
                               capture_output=True)

        if check.returncode == 22 and part != "aa":
            break                       # no more parts
        if check.returncode != 0:
            raise SystemExit(f"Could not get .{part}, please run again")

        print(f"Downloading .{part}...")
        result = subprocess.run(["curl.exe", "-L", "-f", "-O", f"{url}.{part}"],
                                cwd=path)

        if result.returncode != 0:      # if check passed, but download fails
            raise SystemExit(f"Download of .{part} failed, please run again")

    # creates a blank "done" file, to confirm that everything got downloaded
    open(f"{path}/done", "w").close()


print("Enter the date in numbers, to get flight data: ")

year = int(input("Year: "))
month = int(input("Month: "))
day = int(input("Day: "))

path = f"data/{year}{month:02d}{day:02d}"

if not os.path.isfile(f"{path}/done"):
    fetch_data()

os.chdir(path)

print("If you don't know the code, leave it blank")
HEX = input("ENTER PLANE HEX CODE: ").lower()

PARTS = sorted(glob.glob("*.tar.a?"))

# Order of the values inside each point of the trace
FIELDS = [
    "seconds_after_start", "lat", "lon", "alt_ft", "gs_kt", "track_deg",
    "flags", "vs_fpm", "details", "source", "geom_alt_ft", "geom_vs_fpm",
    "ias_kt", "roll_deg",
]


class Joined:
    """Reads the split parts one after another, as if they were one file."""

    def __init__(self, paths):
        self.files = [open(p, "rb") for p in paths]

    def read(self, size):
        while self.files:
            chunk = self.files[0].read(size)
            if chunk:
                return chunk
            self.files.pop(0).close()
        return b""


def find_trace():
    if not HEX:
        return find_hex()

    wanted = f"trace_full_{HEX}.json"
    with tarfile.open(fileobj=Joined(PARTS), mode="r|") as tar:
        for member in tar:
            if member.name.endswith(wanted):
                return tar.extractfile(member).read()
    print(f"{wanted} is not in this archive")
    return find_hex()
    

def find_hex():
    global HEX

    print("[OPTIONAL] Try finding HEX code by registration code")
    proceed = input("Proceed? (y/n): ").lower().strip()    
    if proceed != "y":
        raise SystemExit("Unable to retrieve plane data")

    print("Attempting to find hex using registration code...")
    registration = input("Enter registration code: ")
    wanted = registration.upper().encode()
    counter = 0
    
    with tarfile.open(fileobj=Joined(PARTS), mode="r|") as tar:
        for member in tar:
            if "trace_full_" not in member.name:
                continue

            counter += 1
            if counter % 1000 == 0:
                print(f"Checked {counter} aircrafts...")

            raw = tar.extractfile(member).read()
            if raw[:2] == b"\x1f\x8b":
                raw = gzip.decompress(raw)
            if wanted in raw:
                HEX = member.name.split("trace_full_")[1].removesuffix(".json")
                print("Found:", HEX)
                return raw

    raise SystemExit("Unable to retrieve plane data")


raw = find_trace()
if raw[:2] == b"\x1f\x8b":  # gzip-compressed
    raw = gzip.decompress(raw)
data = json.load(io.BytesIO(raw))

width = max(len(point) for point in data["trace"])
names = FIELDS[:width] + [f"extra_{i}" for i in range(len(FIELDS), width)]

os.makedirs(HEX, exist_ok=True)
with open(f"{HEX}/{HEX}.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["utc"] + names)
    for point in data["trace"]:
        when = datetime.fromtimestamp(data["timestamp"] + point[0], timezone.utc)
        # every value is kept; the nested "details" block stays as JSON text
        values = [json.dumps(v) if isinstance(v, dict) else v for v in point]
        writer.writerow([when.isoformat()] + values)

print(f"Wrote {len(data['trace'])} rows to {HEX}.csv")
