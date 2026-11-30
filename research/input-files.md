# Input files used by the 2026-11-20 research

Both files were uploaded by the project maintainer and are committed unchanged (byte-identical) so that the analyses can be reproduced.

| Repository path | Original upload name | SHA-256 | Contents |
|---|---|---|---|
| [`osm/duitama-sogamoso-bus-routes.json`](../osm/duitama-sogamoso-bus-routes.json) | `export (6).json` | `a0fefed524b01101238962dbcb89cdb3f3ce0c167666ae77ed869d7f7c3a5784` | Raw Overpass JSON from [`overpass/duitama-sogamoso-bus-routes.overpassql`](overpass/duitama-sogamoso-bus-routes.overpassql), `timestamp_osm_base=2026-11-20T04:10:53Z`, 105 `route=bus` relations |
| [`historical/duitama-gtfs-gitlab-2021-12-30.zip`](../historical/duitama-gtfs-gitlab-2021-12-30.zip) | `gtfs (1).zip` | `eec36dfd5dd095c932a3db7cb9866e07ec49ad616b043f6250e6a67112cec112` | Historical Duitama GTFS from GitLab, files dated 2021-12-30: 52 routes, 52 trips, 52 shapes, 1,227 stops, 3,255 stop_times |

## Licensing and provenance

- **OSM export:** © OpenStreetMap contributors, available under the [Open Database License (ODbL) 1.0](https://opendatacommons.org/licenses/odbl/1-0/). Any derived database or feed must keep this attribution and the share-alike conditions.
- **Historical GTFS:** this is a third-party feed. Its original licence has not been recorded here. It is kept as a reference for comparison and is not republished as a current feed.

## Known characteristics of the historical GTFS

The historical feed is a placeholder in several respects. Do not use these values as evidence of how services operate:

- `agency.txt` has a single agency named `default` with URL `https://www.example.com/`.
- `calendar.txt` has one service, `Mo-Su`, valid from 2000-01-01 to 2100-01-01.
- `frequencies.txt` gives every trip a 300 s (5 min) headway from 06:00 to 23:00.

Note also that none of the 82 in-scope OSM relations has stop or platform members, so the historical `stops.txt` is the only existing stop source for Duitama.

## Reproduce

```bash
python scripts/osm_route_length_inventory.py osm/duitama-sogamoso-bus-routes.json > urban-route-metrics.csv
```

Re-running this on 2026-11-30 gave 82 urban relations. It also reproduced the 7 relations with a member-way gap over 100 m, the same set documented in the audits:

- Duitama: 6594055, 6585999, 6594071, 6594078
- Sogamoso: 14534203, 15818613, 14534204
