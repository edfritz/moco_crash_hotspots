import re, pandas as pd

EXPECTED = ["report_number", "crash_date_time", "acrs_report_type", "latitude", "longitude",
            "road_name", "cross_street_name", "related_non_motorist", "light", "weather",
            "surface_condition", "collision_type"]
VALUE_COLS = ["acrs_report_type", "related_non_motorist", "light", "weather",
              "surface_condition", "collision_type"]

def snake(name):
    return re.sub(r"[^a-z0-9]+", "_", name.strip().lower()).strip("_")

df = pd.read_csv("data/raw/crashes.csv", dtype=str, low_memory=False)
df.columns = [snake(c) for c in df.columns]

print("# Data notes (static snapshot)\n")
print(f"Rows in file: {len(df)}\n")
print("## All columns (converted to snake_case)\n")
print(", ".join(df.columns))
missing = [c for c in EXPECTED if c not in df.columns]
print("\n## Expected columns that are MISSING:", missing or "none")

for col in VALUE_COLS:
    if col in df.columns:
        print(f"\n## Values of {col}\n")
        print(df[col].fillna("(blank)").value_counts().head(15).to_string())

lat = pd.to_numeric(df.get("latitude"), errors="coerce")
lon = pd.to_numeric(df.get("longitude"), errors="coerce")
bad = ~(lon.between(-77.53, -76.88) & lat.between(38.93, 39.36))
print(f"\n## Bad or missing coordinates: {bad.mean():.1%}")

if "crash_date_time" in df.columns:
    print("\n## Date format sample:", df.crash_date_time.dropna().head(3).tolist())
    when = pd.to_datetime(df.crash_date_time, errors="coerce", format="mixed")
    print(f"## Unreadable dates: {when.isna().mean():.1%}")
    print("## Newest crash in file:", when.max(), "| Oldest:", when.min())
    print("\n## Crashes per year by severity\n")
    print(pd.crosstab(when.dt.year, df.get("acrs_report_type")).to_string())