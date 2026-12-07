"""Build the reproducible analysis dataset for Chicago 2019-2024.

Input : data/Chicago_Crimes_2019_2024.csv (raw portal slice)
Output: data/clean_incidents.parquet
        outputs/results/cleaning_report.json

Cleaning rules (v1.0):
- parse `date`; drop rows with unparseable dates
- drop duplicate `id` values (keep first)
- coordinates are numeric and inside the Chicago bounding box
  (41.6 <= lat <= 42.05, -88.0 <= lon <= -87.5); rows outside are kept
  for temporal analysis but flagged coord_valid=False
- year/month derived from the parsed date, not the source `year` column
"""

import json
import hashlib
from pathlib import Path
from datetime import datetime

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
CSV = ROOT / "data" / "Chicago_Crimes_2019_2024.csv"
OUT_PARQUET = ROOT / "data" / "clean_incidents.parquet"
OUT_REPORT = ROOT / "outputs" / "results" / "cleaning_report.json"
OUT_REPORT.parent.mkdir(parents=True, exist_ok=True)

CHUNKSIZE = 200_000
USECOLS = [
    "id", "date", "primary_type", "description", "location_description",
    "arrest", "domestic", "beat", "district", "ward", "community_area",
    "latitude", "longitude", "year",
]
LAT_MIN, LAT_MAX = 41.6, 42.05
LON_MIN, LON_MAX = -88.0, -87.5

stats = {
    "input_rows": 0,
    "invalid_date_rows": 0,
    "duplicate_id_rows": 0,
    "missing_coord_rows": 0,
    "out_of_bounds_rows": 0,
    "clean_rows": 0,
    "spatial_rows": 0,
    "missing_community_area": 0,
}
seen_ids: set[str] = set()
year_counts: dict[str, int] = {}
writer = None
schema = None


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def normalise(ch: pd.DataFrame) -> pd.DataFrame:
    ch["date"] = pd.to_datetime(ch["date"], errors="coerce")
    ch["latitude"] = pd.to_numeric(ch["latitude"], errors="coerce")
    ch["longitude"] = pd.to_numeric(ch["longitude"], errors="coerce")
    ch["community_area"] = pd.to_numeric(ch["community_area"], errors="coerce")
    ch["arrest"] = ch["arrest"].astype(str).str.lower().eq("true")
    ch["domestic"] = ch["domestic"].astype(str).str.lower().eq("true")
    ch["year"] = ch["date"].dt.year
    ch["month"] = ch["date"].dt.month
    return ch


print(f"Hashing raw file ...", flush=True)
raw_hash = sha256(CSV)
raw_mtime = datetime.fromtimestamp(CSV.stat().st_mtime).strftime("%Y-%m-%d")

for i, ch in enumerate(pd.read_csv(CSV, usecols=USECOLS, chunksize=CHUNKSIZE, low_memory=True)):
    stats["input_rows"] += len(ch)
    ch = normalise(ch)

    bad_date = int(ch["date"].isna().sum())
    stats["invalid_date_rows"] += bad_date
    ch = ch[ch["date"].notna()]

    dup = ch["id"].astype(str).duplicated()
    # also de-duplicate against earlier chunks
    ids = ch["id"].astype(str)
    cross_dup = ids.isin(seen_ids)
    dup = dup | cross_dup
    stats["duplicate_id_rows"] += int(dup.sum())
    ch = ch[~dup]
    seen_ids.update(ids[~dup].tolist())

    lat_ok = ch["latitude"].between(LAT_MIN, LAT_MAX)
    lon_ok = ch["longitude"].between(LON_MIN, LON_MAX)
    has_coord = ch["latitude"].notna() & ch["longitude"].notna()
    stats["missing_coord_rows"] += int((~has_coord).sum())
    stats["out_of_bounds_rows"] += int((has_coord & ~(lat_ok & lon_ok)).sum())
    ch["coord_valid"] = (has_coord & lat_ok & lon_ok).astype(bool)

    stats["missing_community_area"] += int(ch["community_area"].isna().sum())

    out = ch[[
        "id", "date", "year", "month", "primary_type", "description",
        "location_description", "arrest", "domestic", "beat", "district",
        "ward", "community_area", "latitude", "longitude", "coord_valid",
    ]].copy()
    out["id"] = out["id"].astype(str)
    out["year"] = out["year"].astype("int16")
    out["month"] = out["month"].astype("int8")
    out["primary_type"] = out["primary_type"].fillna("UNKNOWN").astype(str)
    out["description"] = out["description"].fillna("").astype(str)
    out["location_description"] = out["location_description"].fillna("").astype(str)
    out["beat"] = out["beat"].fillna("").astype(str)
    out["district"] = out["district"].fillna("").astype(str)
    out["ward"] = out["ward"].fillna("").astype(str)
    out["community_area"] = out["community_area"].astype("Int16")

    table = pa.Table.from_pandas(out, preserve_index=False)
    if writer is None:
        schema = table.schema
        writer = pq.ParquetWriter(OUT_PARQUET, schema, compression="zstd")
    else:
        table = table.cast(schema)
    writer.write_table(table)

    stats["clean_rows"] += len(out)
    stats["spatial_rows"] += int(out["coord_valid"].sum())
    for y, c in out["year"].value_counts().sort_index().items():
        year_counts[str(int(y))] = year_counts.get(str(int(y)), 0) + int(c)
    print(f"  chunk {i}: input={stats['input_rows']:,} clean={stats['clean_rows']:,}", flush=True)

if writer is not None:
    writer.close()

stats["year_counts"] = year_counts
stats["raw_file_sha256"] = raw_hash
stats["raw_file_mtime"] = raw_mtime
stats["raw_file_size_bytes"] = CSV.stat().st_size
stats["preprocessing_version"] = "v1.0-clean"
stats["bounds"] = {"lat": [LAT_MIN, LAT_MAX], "lon": [LON_MIN, LON_MAX]}

OUT_REPORT.write_text(json.dumps(stats, indent=2), encoding="utf-8")
print(json.dumps(stats, indent=2))
print(f"Wrote {OUT_PARQUET} and {OUT_REPORT}")
