"""Build the made-up Nest Check events that the mock test cases run on.

The file stands in for what the Label Event Details step (core's `process_events_details`)
returns: one row per event, with the form's fields in `event_details` under the titles
EarthRanger shows. dev/pytest-cli.sh hands it to every mock case in place of that step, so mock
runs (and CI) need no EarthRanger connection. The thumbnail and the pictures in README.md and
docs/ are drawn from the same events.

Everything here is invented: 24 nests checked through 2025 by four made-up observers. Nothing
comes from an EarthRanger site. The events are built to show each thing the report flags:

- most nests are checked every three to six weeks, through a breeding season;
- some have one long gap between two checks;
- some are not checked again after mid-year, so they are overdue at the end of the period;
- two are found late in the year, and one is checked only once;
- a few checks are in the file twice (a repeated import) and one has no Nest ID.

The nests are spread over the three regions of the platform's stock spatial feature group
("SpatialGrouperTest": Central, East and West), which a mock run uses for any spatial grouper.
Two nests lie outside all three and one has no location, so they come under "No region", and
NEST_15's last check was recorded across the boundary, in Central, so the whole nest moves
there.

Run it from the repo root, in the compiled workflow's environment:

    pixi run --manifest-path ecoscope-workflows-stationary-subject-sighting-workflow/pixi.toml \\
        python dev/fixtures/build_mock_fixtures.py

It writes dev/mock-io/process-events-details.example-return.parquet. The events are seeded, so
a rebuild gives the same file. Change the script, not the parquet.
"""

import random
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path

import geopandas as gpd
import pyarrow as pa
import pyarrow.parquet as pq
from shapely.geometry import Point

OUT = (
    Path(__file__).parent.parent
    / "mock-io"
    / "process-events-details.example-return.parquet"
)

SEED = 20251
NESTS = 24
YEAR_START = datetime(2025, 1, 6, tzinfo=timezone.utc)
YEAR_END = datetime(2025, 12, 31, tzinfo=timezone.utc)

OBSERVERS = ["Amina Odera", "Baraka Mwangi", "Chidi Lesan", "Dalila Kipto"]

# A point well inside each region of the stock "SpatialGrouperTest" feature group, and one north
# of all of them. Nests are placed within a quarter of a degree of these.
CENTRAL = (36.63, -2.41)
EAST = (34.61, -2.39)
WEST = (39.13, -2.40)
OUTSIDE = (36.60, 0.60)


def _home(n: int) -> tuple[float, float] | None:
    """Where nest `n` is: 1-9 Central, 10-15 East, 16-21 West, 22-23 outside, 24 nowhere."""
    if n <= 9:
        return CENTRAL
    if n <= 15:
        return EAST
    if n <= 21:
        return WEST
    if n <= 23:
        return OUTSIDE
    return None


METHODS = ["Vehicle", "On foot", "Telescope"]

# A nest's season, as (status, number of checks spent in it). The statuses are choices of the
# made-up form's Status field, in the order the form lists them (see the example return of
# get_visit_status_order): Failed, In progress, Inactive, NA, Nest building, Nest lined,
# Post fledging, Success.
SEASON_SUCCESS = [
    ("Inactive", 1),
    ("Nest building", 1),
    ("Nest lined", 1),
    ("In progress", 3),
    ("Post fledging", 1),
    ("Success", 1),
    ("Inactive", 99),
]
SEASON_FAILED = [
    ("Inactive", 1),
    ("Nest building", 1),
    ("Nest lined", 1),
    ("In progress", 2),
    ("Failed", 1),
    ("Inactive", 99),
]
SEASON_QUIET = [("Inactive", 2), ("NA", 1), ("Inactive", 99)]


def _statuses(season: list[tuple[str, int]]) -> list[str]:
    return [status for status, count in season for _ in range(count)]


def _visit_times(rng: random.Random, kind: str) -> list[datetime]:
    """The check times of one nest, by the kind of monitoring it gets."""
    if kind == "once":
        return [
            YEAR_START + timedelta(days=rng.randint(150, 200), hours=rng.randint(6, 16))
        ]

    start_day = rng.randint(180, 230) if kind == "late" else rng.randint(0, 45)
    stop = YEAR_END
    if kind == "dropped":
        stop = YEAR_START + timedelta(days=rng.randint(150, 250))
    gap_at = rng.randint(2, 4) if kind == "gap" else None

    times = []
    when = YEAR_START + timedelta(
        days=start_day, hours=rng.randint(6, 16), minutes=rng.randint(0, 59)
    )
    while when <= stop:
        times.append(when)
        days = rng.randint(21, 44)
        if gap_at is not None and len(times) == gap_at:
            days = rng.randint(75, 110)
        when = when + timedelta(days=days, minutes=rng.randint(-120, 120))
    return times


def build() -> gpd.GeoDataFrame:
    rng = random.Random(SEED)
    kinds = ["regular"] * 11 + ["gap"] * 5 + ["dropped"] * 5 + ["late"] * 2 + ["once"]
    rng.shuffle(kinds)
    rows = []
    serial = 1000
    for n in range(1, NESTS + 1):
        nest = f"NEST_{n:02d}"
        kind = kinds[n - 1]
        season = rng.choice(
            [SEASON_SUCCESS, SEASON_SUCCESS, SEASON_FAILED, SEASON_QUIET]
        )
        statuses = _statuses(season)
        observer = rng.choice(OBSERVERS)
        dx, dy = rng.uniform(-0.25, 0.25), rng.uniform(-0.2, 0.2)
        home = _home(n)
        point = (
            None
            if home is None
            else Point(round(home[0] + dx, 5), round(home[1] + dy, 5))
        )
        times = _visit_times(rng, kind)
        for i, when in enumerate(times):
            where = point
            if nest == "NEST_15" and i == len(times) - 1:
                # The last check was recorded from across the boundary.
                where = Point(
                    round(CENTRAL[0] - 0.9 + dx, 5), round(CENTRAL[1] + dy, 5)
                )
            serial += 1
            rows.append(
                {
                    "id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
                    "time": when,
                    "created_at": when + timedelta(hours=rng.randint(1, 30)),
                    "event_type": "nest_check",
                    "serial_number": serial,
                    "reported_by": {
                        "name": observer
                        if rng.random() < 0.8
                        else rng.choice(OBSERVERS)
                    },
                    "event_details": {
                        "Nest ID": nest,
                        "Status": statuses[i],
                        "Check Method": rng.choice(METHODS),
                        "Comments": None,
                    },
                    "geometry": where,
                }
            )

    # Repeated imports: the same check again, created later. The workflow keeps one of them.
    for row in rng.sample(rows, 6):
        serial += 1
        again = dict(row)
        again["id"] = str(uuid.UUID(int=rng.getrandbits(128), version=4))
        again["created_at"] = row["created_at"] + timedelta(days=rng.randint(20, 60))
        again["serial_number"] = serial
        rows.append(again)

    # A check with no Nest ID: the workflow leaves it out.
    serial += 1
    rows.append(
        {
            "id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
            "time": datetime(2025, 5, 14, 9, 30, tzinfo=timezone.utc),
            "created_at": datetime(2025, 5, 14, 15, 0, tzinfo=timezone.utc),
            "event_type": "nest_check",
            "serial_number": serial,
            "reported_by": {"name": OBSERVERS[0]},
            "event_details": {
                "Nest ID": None,
                "Status": "NA",
                "Check Method": "On foot",
                "Comments": None,
            },
            "geometry": Point(*CENTRAL),
        }
    )
    rows.sort(key=lambda r: (r["time"], r["serial_number"]))
    return gpd.GeoDataFrame(rows, geometry="geometry", crs="EPSG:4326")


def main() -> None:
    events = build()
    keys = list(events["event_details"].iloc[0])
    OUT.parent.mkdir(parents=True, exist_ok=True)
    # geopandas writes the file (with the geometry metadata a reader needs); the details column
    # is then given an explicit struct-of-strings type, which is how every value reaches the
    # workflow anyway.
    events.drop(columns="event_details").assign(event_details=None).to_parquet(
        OUT, index=False
    )
    table = pq.read_table(OUT)
    details = pa.array(
        events["event_details"].tolist(),
        type=pa.struct([(k, pa.string()) for k in keys]),
    )
    table = table.set_column(
        table.schema.get_field_index("event_details"), "event_details", details
    )
    pq.write_table(table, OUT)
    print(
        f"{len(events)} events, {events['event_details'].map(lambda d: d['Nest ID']).nunique()} nests -> {OUT}"
    )


if __name__ == "__main__":
    main()
