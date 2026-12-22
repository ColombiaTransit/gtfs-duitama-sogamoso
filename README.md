# GTFS Duitama and Sogamoso

GTFS feed for the city buses of Duitama and Sogamoso, Boyacá, Colombia.

**Download:** https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/releases/latest/download/gtfs-duitama-sogamoso.zip

This feed is unofficial. All stops and passing times are estimates. The [release notes](https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/releases/latest) list all assumptions.

| City | Routes | Source of the routes | Hours and headways |
|---|---|---|---|
| Sogamoso | 20 | Resolución 0541 of 2024 of INTRASOG | From the same decision |
| Duitama | 26 | OpenStreetMap | Mostly estimated |

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-duitama-sogamoso.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes every table and how it was made.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

## Research

- [Values in the decision for Sogamoso](research/intrasog-0541-2024-routes.csv), with an [analysis](research/intrasog-0541-2024-analysis.md) and a [search for later decisions](research/intrasog-0541-followup-status.md)
- [Search for the Duitama decision of 2003](research/duitama-resolution-3641-search-2026-11-20.md), and a [comparison of the older Duitama feed with OpenStreetMap](research/duitama-gtfs-osm-audit-2026-11-20.md)
- [Operators](research/operator-websites-2026-11-20.md)

The notes mention scripts and data that are no longer in the repository. They are in the history, up to commit `fcae347`.

## Next steps

- Ask the city of Duitama for Resolución 3641 of 2003 with its annexes, and follow the study for a new network.
- Find CEMNAL and San José de Bolívar for route 3TA in Sogamoso, and the missing kilometres of 1TA, 2TA, 4TL and 3FS.
- Check on the street whether Sogamoso runs the routes of 2024.
- Decide on the extension to Pantano de Vargas.
