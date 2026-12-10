import os, re, sys, pandas as pd

RAW = "data/raw/crashes.csv"
COLS = ["report_number", "crash_date_time", "acrs_report_type", "latitude", "longitude",
        "road_name", "cross_street_name", "related_non_motorist", "light", "weather",
        "surface_condition", "collision_type"]
# The file mixes two spellings ("RAINING" / "Rain", "GEORGIA AVE" / "Georgia Ave"),
# so these text columns are trimmed and put in capitals before anything else uses them.
TEXT_COLS = ["acrs_report_type", "road_name", "cross_street_name", "related_non_motorist",
             "light", "weather", "surface_condition", "collision_type"]
# Non-blank values that do NOT mean a pedestrian, cyclist or other person outside a vehicle.
NOT_PED_BIKE = ["", "N/A", "NONE", "OCCUPANT OF MOTOR VEHICLE NOT IN TRANSPORT"]

def snake(name):
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")

def load_raw():
    if not os.path.exists(RAW):
        sys.exit(f"VALIDATION FAILED: {RAW} not found. Download it first (Session 2).")
    df = pd.read_csv(RAW, dtype=str, low_memory=False)
    df.columns = [snake(c) for c in df.columns]
    missing = [c for c in COLS if c not in df.columns]
    if missing:
        sys.exit(f"VALIDATION FAILED: missing columns {missing}. Fix COLS using DATA_NOTES.md.")
    return df[COLS].copy()

def clean(df):
    stats = {"rows_in_file": len(df)}
    for c in TEXT_COLS:
        df[c] = df[c].fillna("").str.strip().str.upper()
    df = df[df.report_number.notna()].drop_duplicates("report_number")

    df["when"] = pd.to_datetime(df["crash_date_time"], errors="coerce", format="mixed")
    stats["bad_dates"] = df.when.isna().mean()
    future = df.when > pd.Timestamp.now() + pd.Timedelta(days=1)   # typos dated in the future
    stats["future_dates"] = int(future.sum())
    df = df[df.when.notna() & ~future]

    end = df.when.max()                                  # window ends at the newest crash in the file
    df = df[df.when > end - pd.DateOffset(months=36)].copy()

    for c in ["latitude", "longitude"]:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    in_county = df.longitude.between(-77.53, -76.88) & df.latitude.between(38.93, 39.36)
    stats["bad_coords"] = 1 - in_county.mean()
    df = df[in_county].copy()

    df["injury_fatal"] = df.acrs_report_type.str.contains("INJURY|FATAL")
    df["fatal"] = df.acrs_report_type.str.contains("FATAL")
    df["ped_bike"] = ~df.related_non_motorist.isin(NOT_PED_BIKE)
    return df, stats

def validate(df, stats):
    problems = []
    if len(df) < 5000:
        problems.append(f"only {len(df)} rows in the 36-month window")
    if stats["bad_dates"] > 0.05:
        problems.append(f"{stats['bad_dates']:.0%} of dates could not be read")
    if stats["bad_coords"] > 0.15:
        problems.append(f"{stats['bad_coords']:.0%} of rows had bad coordinates")
    if not 0.15 < df.injury_fatal.mean() < 0.6:
        problems.append(f"injury share {df.injury_fatal.mean():.0%} looks wrong")
    if not 0.01 < df.ped_bike.mean() < 0.25:
        problems.append(f"pedestrian/bike share {df.ped_bike.mean():.0%} looks wrong")
    if not 0.15 < df.light.str.contains("DARK").mean() < 0.5:
        problems.append("darkness share looks wrong; check the light column's wording")
    if problems:
        sys.exit("VALIDATION FAILED: " + "; ".join(problems))
    age = (pd.Timestamp.now() - df.when.max()).days
    if age > 60:
        print(f"WARNING: newest crash is {age} days old. The site will say so; refresh when you can.")

if __name__ == "__main__":
    df, stats = clean(load_raw())
    validate(df, stats)
    df.to_parquet("data/clean.parquet")
    print(f"\nRows in file: {stats['rows_in_file']} | unreadable dates: {stats['bad_dates']:.1%} "
          f"| future dates removed: {stats['future_dates']} | bad coordinates in window: {stats['bad_coords']:.1%}")
    print(f"Saved {len(df)} crashes from {df.when.min().date()} to {df.when.max().date()}")
    print(f"Injury or fatal: {df.injury_fatal.sum()} | Fatal: {df.fatal.sum()} | Pedestrian or bike: {df.ped_bike.sum()}")
    print(df.groupby(df.when.dt.year)[["injury_fatal", "fatal", "ped_bike"]].sum().to_string())