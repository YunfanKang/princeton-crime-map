# Princeton University Crime Map

An interactive crime map for the Princeton University campus, built from the
[SpotCrime](https://spotcrime.com/NJ/Princeton%20University/daily-archive)
"Princeton University" daily archive.

**Live map:** `https://<your-username>.github.io/princeton-crime-map/`

## Data
- **85 incidents · Mar 1 – May 20, 2026** (the extent SpotCrime retains for this feed)
- Categories: Theft 39, Assault 26, Other 15, Vandalism 4, Arrest 1
- Campus + a few affiliated Princeton sites; block/point coordinates as published

> SpotCrime is an aggregator; the underlying source is the Princeton University
> Department of Public Safety crime log. SpotCrime only keeps a recent rolling
> window, so this is a **static snapshot** — it does not auto-update, and history
> before March 2026 is not available from this source.

## Features
Heatmap / clustered-pin views, type/date/hour filters, location search, and an
A→B route planner with a safety score (walk/bike/drive). Self-contained HTML
(`index.html`); map tiles, geocoding and routing use OpenStreetMap/CARTO/OSRM.

## Setup (GitHub Pages)
Settings → Pages → Source: **Deploy from a branch**, Branch: `main` / `/ (root)`.

## Rebuild
```bash
python build_princeton_map.py   # reads princeton_crime_data.json -> princeton_crime_map.html
cp princeton_crime_map.html index.html
```
