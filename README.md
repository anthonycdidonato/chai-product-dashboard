# CHAI Product Download Dashboard

A simple, static dashboard summarizing adoption and trends across CHAI's published
resources (governance framework, best-practice guides, tools, and reports), based on
gated download submissions.

**Live site:** _enabled via GitHub Pages — see the repository's Pages settings._

## What it shows

- **KPIs** — total downloads, number of unique products, organizations, and months tracked.
- **Cumulative downloads over time** and **monthly volume** stacked by product family.
- **Downloads by product family** (Governance Framework, Responsible AI Guide, Best Practice
  Guides, Medicaid AI Series, Reports, Tools).
- **Per-product table** with each product's monthly trend sparkline.
- **Organizations** — top self-reported organizations and distinct-org engagement over time.

## Privacy

This dashboard contains **no personally identifiable information**. The source exports
include submitter names and email addresses; those fields are never processed into or
displayed by the dashboard. Only the following are aggregated:

- `assetUrl` → normalized product name + total download count
- `organization` (self-reported, free-text)
- `timestamp`

All aggregation happens offline; `data.json` holds only counts and timestamps.

## Files

- `index.html` — the dashboard (vanilla HTML/CSS + Chart.js via CDN).
- `data.json` — pre-aggregated, de-identified data.

Branding follows the CHAI visual identity color system.
