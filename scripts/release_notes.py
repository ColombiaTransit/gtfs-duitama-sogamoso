"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import defaultdict
from pathlib import Path


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-duitama-sogamoso.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info, trips, bands = rows("routes"), rows("stops"), rows("feed_info")[0], rows("trips"), rows("frequencies")
        agency = {a["agency_id"]: a["agency_name"] for a in rows("agency")}
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    route = {t["trip_id"]: (t["route_id"], t["service_id"]) for t in trips}
    minutes = defaultdict(set)
    for f in bands:
        minutes[route[f["trip_id"]]].add(int(f["headway_secs"]) // 60)
    # Fixed departures are the trips without a frequency.
    fixed = {t["route_id"] for t in trips} - {r for r, _ in minutes}

    def table(prefix):
        print("| Company | Route | Weekdays | Saturday | Sunday and public holidays |\n|---|---|---|---|---|")
        for r in routes:
            if r["route_id"].startswith(prefix):
                cells = " | ".join("/".join(map(str, sorted(minutes[r["route_id"], s]))) + " min" for s in ("weekday", "saturday", "sunday"))
                if r["route_id"] in fixed:
                    cells = " | ".join(["4 departures each way"] * 3)
                print(f"| {agency[r['agency_id']]} | {r['route_short_name']} {r['route_long_name']} | {cells} |")

    print("""GTFS feed for the city buses of Duitama and Sogamoso, in Boyacá. Unofficial: made by ColombiaTransit, not by the cities or the bus companies.

**Sogamoso follows an official decision.** The 20 routes, their streets, hours and headways come from Resolución 0541 of March 2024 of INTRASOG, the transport authority. Nobody has checked on the street that the buses really run this way.

**Duitama is less certain.** The 26 authorised routes are on OpenStreetMap, but the companies publish no timetable. Most headways in Duitama are estimates. The city is also studying a new network, so the routes can change.

**All stops and passing times are estimates.**

**Download:** https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/releases/latest/download/gtfs-duitama-sogamoso.zip

### Sogamoso
""")
    table("s-")
    print("\nOn weekdays the smallest number is the peak: 06:00-09:00, 12:00-15:00 and 17:00-19:00.\n\n### Duitama\n")
    table("d-")
    print(f"""
Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## From published sources

- **Sogamoso:** [Resolución 0541 of 2024](https://www.intrasog.gov.co/wp-content/uploads/2024/03/RESOLUCION-0541.pdf). Later decisions were searched up to December 2026, and none that changes these routes was found.
- **Duitama, routes:** OpenStreetMap, mapped in 2016. The number of routes per company matches the 26 that the city authorised.
- **Duitama, headways of A7, A12, C5 and C8:** the authorised values, 9, 10, 6 and 6 minutes from 05:30 to 20:00, quoted in a [court ruling of 2024](https://publicacionesprocesales.ramajudicial.gov.co/documents/6098902/7631478/Sentencia%2BTutela%2B15238-40-88-004-2024-00037-00%2B%281%29.pdf/8659b89a-6577-df5a-b32c-839303be0ecd?t=1717019090173). The ruling does not name C8 next to its value, but the list of vehicles points to it.
- **Duitama, headway of A5:** 10 minutes, from a decree of 2002 that the transport secretary cited in the [city council in 2025](https://www.concejomunicipaldeduitama.gov.co/wp-content/uploads/2025/06/Acta-N%C2%B0-036-2025.pdf).

## Assumptions for Sogamoso

- **Late evening:** ten routes run until 21:00, 22:00 or 23:00, but the hour tables stop at 20:00. After 20:00 the feed uses twice the off-peak headway.
- **4TA:** the hour table stops at 19:00. The feed uses the off-peak headway until 20:00, the end of service.
- **Weekends:** 06:00 to 19:00, as in the decision. Public holidays run as Sundays.
- **3TA:** the decision continues to CEMNAL and San José de Bolívar. These places could not be found on the map, so the feed ends at La Ramada. The route is 6 km shorter than in the decision.
- **1TA, 2TA, 4TL and 3FS:** 2 to 5 km shorter than in the decision, although all streets that could be found are in. The feed probably misses a branch at the edge of the city.
- **5C to Límites Aquitania:** 4 departures each way, at the times in the decision. It does not say on which days, so the feed runs them daily.
- **4FS:** the few extra departures to Pedregal are not included. The decision gives no separate weekend service, so the feed repeats the weekday.

## Assumptions for Duitama

- **Hours:** all routes run from 05:30 to 20:00, the hours of the four routes in the ruling.
- **A1, A2, A3, A6, A9, A10 and A11:** based on a temporary timetable of Transportes Tundama, probably of June 2020. A1 and A2 had a bus every 6 minutes in it. The feed uses 7, the average that the city gives for all routes.
- **A4, A8, A13 and B7:** 15 minutes, an estimate.
- **B1 to B6, C1, C2, C3 and C7:** 10 minutes, an estimate.
- **Weekends:** Saturdays run as weekdays. Sundays and public holidays have half the service.

## Assumptions for both cities

- **Lines in Sogamoso:** traced along the street names in the decision, with respect for one-way streets.
- **Bus stops:** placed near street crossings, about every 300 metres in town and 700 metres outside town. On 5C they are up to 1.8 km apart in the mountains.
- **Travel times:** the trip times in the decision for Sogamoso, and 17 km/h on average for Duitama.

**Not included:** the extension from Duitama to Pantano de Vargas that started in December 2025, buses between cities, and fares.

Corrections are welcome as an [issue](https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/issues), in Spanish or English. [PROVENANCE.md](https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/blob/main/data/PROVENANCE.md) describes how the data was made.

Lines, stops and stop names contain data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright).

> **En español:** feed no oficial. Las rutas, horarios y frecuencias de Sogamoso vienen de la Resolución 0541 de 2024 de INTRASOG. Las rutas de Duitama vienen de OpenStreetMap y casi todas sus frecuencias son estimadas. Todos los paraderos y las horas de paso son aproximados.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
