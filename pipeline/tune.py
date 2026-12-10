import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from cluster import load, find_clusters

pts = load()
sets = {"injury": (pts[pts.injury_fatal], [8, 12, 20], 5, 150),
        "pedbike": (pts[pts.ped_bike], [4, 6, 10], 3, 60)}
fig, axes = plt.subplots(1, 2, figsize=(14, 7))
for ax, (name, (subset, sizes, samples, biggest)) in zip(axes, sets.items()):
    print(f"\n{name}: {len(subset)} crashes")
    for size in sizes:
        s = dict(min_cluster_size=size, min_samples=min(samples, size), max_cluster_size=biggest)
        found = find_clusters(subset, s)
        if found.empty:
            print(f"  min_cluster_size {size:>2}: no clusters")
            continue
        widths = [max(g.total_bounds[2] - g.total_bounds[0], g.total_bounds[3] - g.total_bounds[1])
                  for _, g in found.groupby("cluster")]
        print(f"  min_cluster_size {size:>2}: {found.cluster.nunique():>4} clusters, "
              f"{len(found) / len(subset):4.0%} of crashes clustered, median width {np.median(widths):4.0f} m")
        if size == sizes[1]:
            ax.scatter(subset.geometry.x, subset.geometry.y, s=0.2, c="lightgrey")
            ax.scatter(found.geometry.x, found.geometry.y, s=1, c=found.cluster % 10, cmap="tab10")
            ax.set_title(f"{name}, min_cluster_size {size}")
            ax.set_axis_off()
plt.savefig("tuning.png", dpi=110, bbox_inches="tight")
print("\nSaved tuning.png in the top folder")