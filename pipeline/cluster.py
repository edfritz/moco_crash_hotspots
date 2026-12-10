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