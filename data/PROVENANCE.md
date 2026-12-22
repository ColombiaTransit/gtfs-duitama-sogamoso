# Where the data comes from

Made on 22 December 2026 from:

- **Resolución 0541 of 20 March 2024 of INTRASOG** for Sogamoso: https://www.intrasog.gov.co/wp-content/uploads/2024/03/RESOLUCION-0541.pdf. The values are in [a table](../research/intrasog-0541-2024-routes.csv).
- **OpenStreetMap:** the 52 route relations of Duitama, and streets, crossings, landmarks and bus stops in both cities.
- **Headways in Duitama:** a court ruling of 2024, council minutes of 2025 and a temporary timetable of Transportes Tundama. See the [release notes](https://github.com/ColombiaTransit/gtfs-duitama-sogamoso/releases/latest).

| File | Contents |
|---|---|
| `routes.csv` | Routes. `d-` is Duitama, `s-` is Sogamoso |
| `stops.csv` | Stops. `osm-…` is a stop in OpenStreetMap, `i-…` stands at a terminal, `e-…` is an estimate |
| `patterns.csv` | Stop order per pattern, with the distance along the line in metres, the run time in seconds and the headsign from that stop |
| `shapes.csv` | Route lines |
| `service.csv` | Service hours and headway per pattern and day type |
| `departures.csv` | Fixed departure times, every day. Only for 5C |

## How it was made

- **Lines in Duitama:** the members of each relation were put in order. Gaps or parts against a one-way street were repaired on A5, A13, B2 and B7. A12 and C1 still have about 40 metres against the direction.
- **Lines in Sogamoso:** traced over the streets in the order of the decision, not from the 30 older relations in OpenStreetMap. No line goes against a one-way street. For 16 of the 20 routes the length is within 12 percent of the decision. Some examples, and all larger differences:

  | Route | Decision | Feed |
  |---|---|---|
  | 1C | 13.7 km | 13.7 km |
  | 5TL | 16.7 km | 16.4 km |
  | 5C | 33.5 km | 33.0 km |
  | 2TL | 13.8 km | 15.6 km |
  | 2TA | 25 km | 22.4 km |
  | 3FS | 23 km | 20.9 km |
  | 4TL | 20 km | 17.3 km |
  | 1TA | 26 km | 21.5 km |
  | 3TA | 22 km | 15.9 km |

- **End of 5C:** the decision only says Límites Aquitania. The end point is where the road reaches the length in the decision.
- **Loops:** most routes in Sogamoso are one loop. The headsign changes at the far end.
- **Stops:** existing stops on the right-hand side of the road come first. The rest were placed just before a crossing: 200 to 460 metres apart in town, 400 to 1200 metres outside town and 1000 to 3000 metres on the mountain road of 5C. Routes on the same street share their stops.
- **Names:** the crossing, or the street with the nearest neighbourhood. A landmark is in brackets when it is close.
- **Run times:** in Sogamoso the average of the peak and off-peak trip times in the decision, with a maximum of 21 km/h. In Duitama 17 km/h. Roads outside town count as 1.7 times faster than city streets.
- **Company websites:** none of the companies has one, so the feed links to the city of Duitama and to INTRASOG.

The original OpenStreetMap export, the feed of 2021 and older scripts are in the repository history up to commit `fcae347`.
