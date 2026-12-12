# Montgomery County Crash Hotspots (excluding interstates)

A public map that shows where serious traffic crashes cluster in
Montgomery County, Maryland, and indicates which of those clusters *might* be getting worse.

**See the map:** https://edfritz.github.io/moco_crash_hotspots/
**Read the initial report (Regis University, MSDS-688 AI, Dr. Ghulam Mujtaba)** https://github.com/edfritz/moco_crash_hotspots/blob/main/docs/Edison%20Fritz%20-%20Case%20Study%20Report%20MSDS-688%20AI.pdf

---
## Thanks to 

**Regis MSDS**:  https://www.regis.edu/academics/majors-and-programs/graduate/data-science-ms
**Dr. Mujtaba**:  https://github.com/iamgmujtaba

---

## What the map shows

- **Hotspots** – shaded areas where crashes that hurt people happen close
  together, again and again. Darker colors mean more crashes per year.
- **Two views** – switch between:
  - crashes that **injured or killed someone**, and
  - crashes that involved a **pedestrian or cyclist**.
- **Click any hotspot** to see, in plain words:
  - about how many crashes happen there each year,
  - the count for each of the last three years,
  - what's different about crashes there compared with the rest of the county
    (for example, "in the dark, 2.1 times the county average").
- **Getting worse** – hotspots with a dashed purple outline had noticeably more
  crashes in the past year than their normal ups and downs would explain.
- **Places with the most crashes** – a ranked list on the right. Click a place
  to jump to it on the map.

## Who it's for

- Drivers, pedestrians, and cyclists (as only one potential indicator to look further)
- Residents (as only one potential indicator to look further)
- Planners and decision-makers (as only one potential indicator to research further)

## What it does not show

- **It is not a danger rating.** Busy roads have more crashes in part because
  more people use them.  The county data doesn't include traffic volume, so the
  map can't say how risky a road is *per vehicle* or driver. (Experimenting w/ workarounds)
- **Interstates are not included.** Crashes on I-270 and I-495 are mostly handled by
  the Maryland State Police and are generally not included in this data.
- **Quiet rural roads don't show up (yet).** Crashes there are usually too spread out
  to form a hotspot, even when the road is risky.  (Experimenting w/ workarounds)
- **It shows patterns, not causes.** "More crashes in the dark here" is a clue
  worth looking into, not proof that lighting is the problem.
- **"Getting worse" is only warning indicator.**  About 1 out of 40 places can be flagged 
  just by chance.
- **The data is preliminary.**  Police reports can be adjusted later.
- **Not for legal, insurance, or navigation use.**

## Where the data comes from

- **Source:** Montgomery County Open Data –
  [Crash Reporting – Incidents Data](https://catalog.data.gov/dataset/crash-reporting-incidents-data)
- **Reported by:** Montgomery County Police, Gaithersburg Police, Rockville
  Police, and Maryland-National Capital Park Police.
- **Time period used:** the most recent 3 years are taken from the downloaded file. The
  exact dates are shown at the top of the map.
- **Background map:** Maps © OpenStreetMap contributors (styled grey so hotspots stand out).
- **JavaScript:** [Leaflet JS](https://leafletjs.com/), © [Volodymyr Agafonkin](https://agafonkin.com/)

## How it works (in plain terms)

1. **Download** the county's crash file (one row per reported crash).
2. **Clean it up:**
   - keep the last 3 years,
   - remove records with impossible locations or dates,
   - fix spelling differences (for example, "RAINING" and "Rain" need standardized).
3. **Split crashes into two groups:** injury/fatal, and pedestrian/bike.
4. **Find hotspots** with the sci-kitlearn clustering method **HDBSCAN**. It
   looks for places where crashes are packed more tightly than the area around
   them and leaves scattered, one-off crashes alone.  It uncovers the number of clusters.
5. **Keep only solid hotspots.** A hotspot must:
   - have enough crashes (at least 15 injury crashes, or 8 pedestrian/bike
     crashes, in 3 years),
   - be packed closely together,
   - be no more than 1,200 meters across,
   - have crashes in at least 2 of the 3 years (so one bad stretch doesn't
     count as a lasting problem).
6. **Describe each hotspot.** Compare the conditions of its crashes (darkness,
   rain, wet roads, rush hour, weekends, type of collision) with the county as a
   whole. A condition is shown only if it's at least 1.5 times as common there
   *and* backed by at least 5 crashes.
7. **Flag "getting worse."** Compare the last 12 months with the hotspot's
   normal level (the average of the two years before). Flag it only if the jump
   is bigger than normal year-to-year swings would explain (a statistical rule
   based on the Poisson distribution) *and* is at least 4 crashes.
8. **Publish** the results as small map files that the website reads.

### Latest results

| Group | Crashes in 3 years | Hotspots | Getting worse |
| --- | --- | --- | --- |
| Injury or fatal | 9,985 | 152 | 3 |
| Pedestrian or bike | 2,018 | 34 | 1 |

### Settings chosen, and why

| Group | Minimum crashes | How tightly packed | Why |
| --- | --- | --- | --- |
| Injury or fatal | 15 | 10 | About 150 hotspots, each a few city blocks long |
| Pedestrian or bike | 8 | 8 | Fewer places, but stronger evidence for each one |

More detail on every decision is in [`DATA_NOTES.md`](DATA_NOTES.md).

## What's in this repository

| File or folder | What it is |
| --- | --- |
| `docs/` | The website (GitHub Pages publishes this folder) |
| `docs/index.html`, `docs/style.css`, `docs/app.js` | The page, its look, and the map logic |
| `docs/data/` | The hotspot map files and `meta.json` (data dates and settings) |
| `pipeline/explore_static.py` | Prints a quick summary of the raw data |
| `pipeline/clean_static.py` | Cleans the raw data and checks it for problems |
| `pipeline/tune.py` | Compares clustering settings (used once, when choosing settings) |
| `pipeline/cluster.py` | Finds the hotspots, describes them, and writes the map files |
| `refresh.sh` | One command to download fresh data and rebuild the map |
| `DATA_NOTES.md` | Notes on the data, checks, and every decision made |
| `requirements.txt` | The Python libraries needed |

The raw data (`data/`) is not stored in this repository because it is large.
It's downloaded when you refresh.

## How to update the map with new data

1. Open the repository on GitHub, click **Code → Codespaces**, and open the
   codespace.
2. In the terminal at the bottom, run:

   ```bash
   ./refresh.sh
   ```

   This downloads the latest crash file, cleans and checks it, finds the
   hotspots, and publishes the update. If any check fails, it stops, and the
   website keeps showing the last good version.

3. Wait 2 minutes, then reload the site. The dates at the top should change.

4. Stop the codespace when you're done.

If the download fails, export the .CSV manually from the county's dataset
page, upload it into the codespace as `data/raw/crashes.csv`, and run:

```bash
python pipeline/clean_static.py && python pipeline/cluster.py
git add docs/data && git commit -m "Data refresh" && git push
```

## How to run it from scratch

```bash
pip install -r requirements.txt
mkdir -p data/raw
curl -L --fail -o data/raw/crashes.csv \
  "https://data.montgomerycountymd.gov/api/views/bhju-22kf/rows.csv?accessType=DOWNLOAD"
python pipeline/clean_static.py
python pipeline/cluster.py
cd docs && python -m http.server 8000
```

Then open port 8000 in your browser (in a Codespace, use the **Ports** tab).

## Built with

- [Python](https://www.python.org/): pandas, GeoPandas, Shapely,
  scikit-learn (HDBSCAN), and SciPy
- [Leaflet](https://leafletjs.com/) for the interactive map
- [OpenStreetMap](https://www.openstreetmap.org/copyright) for the background map
- [GitHub Pages](https://pages.github.com/) for hosting the page

## Ideas for the future

- Interpolate local traffic from sparse state traffic data, so risk can
  be made relative to the number of vehicles.
- Add state crash data so interstates can be included.
- Refresh the data automatically every week.
- Add a way for residents and planners to send feedback.

## Questions or corrections

Please open an Issue on this repo and share it.
