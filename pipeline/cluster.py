import json, sys, numpy as np, pandas as pd, geopandas as gpd, shapely
from scipy.stats import poisson
from sklearn.cluster import HDBSCAN

#SETTINGS = {"injury": dict(min_cluster_size=12, min_samples=5, max_cluster_size=150),
#            "pedbike": dict(min_cluster_size=6, min_samples=3, max_cluster_size=60)}

SETTINGS = {"injury": dict(min_cluster_size=15, min_samples=10, max_cluster_size=150),
            "pedbike": dict(min_cluster_size=8, min_samples=8, max_cluster_size=60)}

def xy(g):
    return np.column_stack([g.geometry.x, g.geometry.y])

def find_clusters(pts, s):
    """Label dense groups of crashes; split any group wider than 800 m."""
    pts = pts.assign(cluster=HDBSCAN(**s).fit_predict(xy(pts)))
    pts = pts[pts.cluster >= 0]
    if pts.empty:
        return pts
    out, next_id = [], pts.cluster.max() + 1
    for _, g in pts.groupby("cluster"):
        x0, y0, x1, y1 = g.total_bounds
        if max(x1 - x0, y1 - y0) <= 800 or len(g) < 2 * s["min_cluster_size"]:
            out.append(g)
            continue
        sub = HDBSCAN(min_cluster_size=s["min_cluster_size"], min_samples=s["min_samples"],
                      cluster_selection_method="leaf").fit_predict(xy(g))
        g = g.assign(cluster=np.where(sub >= 0, sub + next_id, -1))
        next_id += sub.max() + 2
        out.append(g[g.cluster >= 0])
    return pd.concat(out)

def load():
    """Read the cleaned crashes and convert to Maryland State Plane meters."""
    df = pd.read_parquet("data/clean.parquet")
    return gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.longitude, df.latitude),
                            crs=4326).to_crs(26985)


FACTORS = {
    "Darkness": lambda d: d.light.str.contains("DARK"),
    "Rain or snow": lambda d: d.weather.str.contains("RAIN|SNOW|SLEET"),
    "Wet or icy road": lambda d: d.surface_condition.str.contains("WET|ICE|SNOW"),
    "Weekday rush hour": lambda d: d.when.dt.hour.isin([7, 8, 9, 16, 17, 18]) & (d.when.dt.day_of_week < 5),
    "Weekend": lambda d: d.when.dt.day_of_week >= 5,
    "Rear-end": lambda d: d.collision_type.str.contains("REAR END|FRONT TO REAR"),
    "Turning or angle": lambda d: d.collision_type.str.contains("LEFT|RIGHT|ANGLE"),
    "Pedestrian or bike": lambda d: d.ped_bike,
}

import re, string

def nice_road(r):
    """'GEORGIA AVE (SB/L)' -> 'Georgia Ave'; placeholders like 'NO NAME' -> ''."""
    r = re.sub(r"\s*\(.*?\)", "", str(r)).strip().upper()
    return "" if r in ("", "NO NAME", "UNKNOWN", "N/A", "NAN") else string.capwords(r)

def summarize(g, county, end, min_n):
    """Profile one cluster; return None if it is too small or too one-off to trust."""
    edges = [end - pd.DateOffset(months=12 * k) for k in range(4)]
    per_year = [int(((g.when > edges[k + 1]) & (g.when <= edges[k])).sum()) for k in range(3)]
    if len(g) < min_n or sum(c > 0 for c in per_year) < 2:
        return None
    x0, y0, x1, y1 = g.total_bounds
    if max(x1 - x0, y1 - y0) > 1200:      # too spread out to call a hotspot
        return None
    prior = max((per_year[1] + per_year[2]) / 2, 0.5)
    rising = per_year[0] > poisson.ppf(0.975, prior) and per_year[0] - prior >= 4
    factors = []
    for name in FACTORS:
        n = int(g[name].sum())
        lift = (n / len(g)) / county[name] if county[name] else 0
        if n >= 5 and lift >= 1.5:
            factors.append(f"{name}: {lift:.1f}× the county rate")
    names = g.road_name.fillna("").map(nice_road)
    roads = names[names != ""].value_counts().index[:2].tolist()
    hull = shapely.convex_hull(shapely.union_all(list(g.geometry))).buffer(30)
    c = hull.centroid
    return {"id": f"{int(c.x // 250)}-{int(c.y // 250)}", "roads": ", ".join(roads),
            "crashes": len(g), "per_year": round(len(g) / 3, 1), "fatal": int(g.fatal.sum()),
            "trend": per_year[::-1], "rising": bool(rising), "factors": factors, "geometry": hull}

if __name__ == "__main__":

    pts = load()

    for name, f in FACTORS.items():
        pts[name] = f(pts)
    end = pts.when.max()
    meta = {"run": pd.Timestamp.now().isoformat(timespec="minutes"),
            "data_from": str(pts.when.min().date()), "data_to": str(end.date()),
            "settings": SETTINGS, "layers": {}}

    for layer, subset in {"injury": pts[pts.injury_fatal], "pedbike": pts[pts.ped_bike]}.items():
        county = {n: subset[n].mean() for n in FACTORS}
        found = find_clusters(subset, SETTINGS[layer])
        min_n = SETTINGS[layer]["min_cluster_size"]
        rows = [r for _, g in found.groupby("cluster") if (r := summarize(g, county, end, min_n))]

        if not rows:
            sys.exit(f"VALIDATION FAILED: no clusters found for {layer}")
        out = gpd.GeoDataFrame(rows, geometry="geometry", crs=26985).to_crs(4326)
        out["geometry"] = out.geometry.set_precision(0.00001)

        with open(f"docs/data/clusters_{layer}.geojson", "w") as fh:
            fh.write(out.to_json())
        meta["layers"][layer] = {"crashes": len(subset), "clusters": len(out),
                                 "rising": int(out.rising.sum())}
    with open("docs/data/meta.json", "w") as fh:
        json.dump(meta, fh, indent=1)
    print(json.dumps(meta["layers"], indent=1))