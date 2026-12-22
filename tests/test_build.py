import csv
import math
import sys
import unittest
from collections import defaultdict
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_gtfs as b


def dist(a, c):
    return math.hypot((a[0] - c[0]) * 110590, (a[1] - c[1]) * 110270)

LINES, PATTERNS = 46, 76


class FeedTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = b.build(date(2026, 12, 22))
        cls.stops = {s["stop_id"]: (float(s["stop_lat"]), float(s["stop_lon"])) for s in cls.t["stops"]}
        cls.lines, cls.patterns = defaultdict(list), defaultdict(list)
        for p in cls.t["shapes"]:
            cls.lines[p["shape_id"]].append((float(p["shape_dist_traveled"]), float(p["shape_pt_lat"]), float(p["shape_pt_lon"])))
        for r in b.read("patterns"):
            cls.patterns[r["pattern_id"]].append((r["stop_id"], float(r["shape_dist_traveled"])))

    def test_counts(self):
        self.assertEqual((len(self.t["routes"]), len(self.patterns), len(self.lines)), (LINES, PATTERNS, PATTERNS))
        self.assertEqual({s["stop_id"] for s in self.t["stop_times"]}, set(self.stops))
        for pid, stops in self.patterns.items():
            self.assertGreaterEqual(len(stops), 9, pid)

    def test_stops_lie_on_their_line(self):
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q = line[i - 1], line[i]
                f = (s - p[0]) / ((q[0] - p[0]) or 1)
                self.assertLess(dist((p[1] + f * (q[1] - p[1]), p[2] + f * (q[2] - p[2])), self.stops[sid]), 61, (pid, sid))

    def test_distances_match_the_line(self):
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                self.assertLess(abs(dist(p[1:], q[1:]) - (q[0] - p[0])), 3, pid)
            for (_, x), (_, y) in zip(self.patterns[pid], self.patterns[pid][1:]):
                self.assertGreater(y, x, pid)

    def test_loops_and_directions(self):
        directions = defaultdict(set)
        for r in b.read("patterns"):
            directions[r["route_id"]].add((r["pattern_id"], r["direction_id"]))
        for rid, found in directions.items():
            loop = {p for p, _ in found} == {rid}
            self.assertEqual(len(found), 1 if loop else 2, rid)
            ends = [self.patterns[p] for p, _ in sorted(found)]
            if loop:
                self.assertLess(dist(self.stops[ends[0][0][0]], self.stops[ends[0][-1][0]]), 900, rid)
            else:
                for x, y in (ends, ends[::-1]):
                    self.assertLess(dist(self.stops[x[-1][0]], self.stops[y[0][0]]), 900, rid)
        for pid, stops in self.patterns.items():
            self.assertTrue(all(x[0] != y[0] for x, y in zip(stops, stops[1:])), pid)

    def test_buses_follow_the_one_way_streets_in_the_centre(self):
        streets = [
            # Duitama: Calles 13, 14, 15, 17 and 18, Carreras 14 and 17.
            ((5.82342, -73.03375), (5.82860, -73.03674)), ((5.82899, -73.03609), (5.82377, -73.03313)),
            ((5.83368, -73.03783), (5.82414, -73.03231)), ((5.82501, -73.03089), (5.83360, -73.03583)),
            ((5.83074, -73.03323), (5.82553, -73.03001)), ((5.83034, -73.03196), (5.82708, -73.03753)),
            ((5.82385, -73.03821), (5.82848, -73.02982)),
            # Sogamoso: Calles 10, 12 and 18, Carreras 10, 11, 12 and 13.
            ((5.71223, -72.92632), (5.71808, -72.93644)), ((5.71553, -72.92795), (5.71670, -72.93022)),
            ((5.71954, -72.92272), (5.72189, -72.92714)), ((5.71969, -72.92462), (5.70970, -72.92999)),
            ((5.71831, -72.92641), (5.72353, -72.92343)), ((5.72380, -72.92568), (5.72006, -72.92712)),
            ((5.71474, -72.93046), (5.72027, -72.92746))]
        seen = 0
        for pid, line in self.lines.items():
            for p, q in zip(line, line[1:]):
                m = ((p[1] + q[1]) / 2, (p[2] + q[2]) / 2)
                for a, c in streets:
                    d = ((c[0] - a[0]) / dist(a, c), (c[1] - a[1]) / dist(a, c))
                    along = (m[0] - a[0]) * 110590 * d[0] * 110590 + (m[1] - a[1]) * 110270 * d[1] * 110270
                    across = abs((m[0] - a[0]) * 110590 * d[1] * 110270 - (m[1] - a[1]) * 110270 * d[0] * 110590)
                    move = (q[1] - p[1]) * 110590 * d[0] * 110590 + (q[2] - p[2]) * 110270 * d[1] * 110270
                    if 30 < along < dist(a, c) - 30 and across < 15 and abs(move) > max(25, 0.9 * dist(p[1:], q[1:])):
                        seen += 1
                        self.assertGreater(move, 0, (pid, m))
        self.assertGreater(seen, 40)

    def test_stops_are_on_the_right_hand_side(self):
        right = total = 0
        for pid, stops in self.patterns.items():
            line = self.lines[pid]
            for sid, s in stops[1:-1]:
                i = max(1, next((i for i, p in enumerate(line) if p[0] >= s), len(line) - 1))
                p, q, x = line[i - 1], line[i], self.stops[sid]
                cross = ((q[2] - p[2]) * (x[0] - p[1]) - (q[1] - p[1]) * (x[1] - p[2]))
                right += cross < 0
                total += 1
        self.assertGreater(right / total, 0.9)

    def test_sogamoso_follows_the_official_headways(self):
        columns = {"06:00:00": "peak_headway_min", "09:00:00": "offpeak_headway_min"}
        with open(b.ROOT / "research/intrasog-0541-2024-routes.csv", encoding="utf-8") as f:
            official = {"s-" + r["official_route_code"].lower(): r for r in csv.DictReader(f)}
        self.assertEqual(set(official), {r["route_id"] for r in self.t["routes"] if r["route_id"].startswith("s-")})
        for r in b.read("service"):
            rid = "-".join(r["pattern_id"].split("-")[:2])
            if rid in official and rid != "s-4fs":
                column = "weekend_headway_min" if r["service_id"] != "weekday" else columns.get(r["start_time"])
                if column:
                    self.assertEqual(int(r["headway_secs"]), int(official[rid][column]) * 60, r)

    def test_fixed_departures_to_aquitania(self):
        first = {s["trip_id"]: s["departure_time"] for s in self.t["stop_times"] if s["stop_sequence"] == 1}
        found = defaultdict(list)
        for trip in self.t["trips"]:
            if trip["route_id"] == "s-5c" and trip["service_id"] == "weekday":
                found[trip["direction_id"]].append(first[trip["trip_id"]][:5])
        self.assertEqual({k: sorted(v) for k, v in found.items()},
                         {"0": ["06:30", "11:30", "13:30", "16:30"], "1": ["06:30", "08:30", "14:00", "16:30"]})

    def test_public_names(self):
        for s in self.t["stops"]:
            self.assertNotRegex(s["stop_name"].lower(), r"^$|paradero|estimada|rural$|t[eé]cnico")

    def test_no_gaps_or_detours_between_stops(self):
        for pid, stops in self.patterns.items():
            for (a, x), (c, y) in zip(stops, stops[1:]):
                self.assertLess(y - x, 1900, (pid, a, c))

    def test_headsign_changes_once_on_loops(self):
        signs = defaultdict(list)
        for r in b.read("patterns"):
            signs[r["pattern_id"]].append(r["headsign"])
        for pid, s in signs.items():
            self.assertEqual(sum(x != y for x, y in zip(s, s[1:])), 1 if pid in {r["route_id"] for r in b.read("routes")} else 0, pid)

    def test_speeds_are_plausible(self):
        last = {}
        for r in b.read("patterns"):
            last[r["pattern_id"]] = float(r["shape_dist_traveled"]) / max(1, int(r["run_seconds"])) * 3.6
        for pid, speed in last.items():
            self.assertTrue(11 < speed < 22, (pid, speed))

    def test_frequencies_and_calendar(self):
        last = {}
        for f in self.t["frequencies"]:
            self.assertLess(f["start_time"], f["end_time"])
            self.assertGreaterEqual(f["start_time"], last.get(f["trip_id"], ""))
            last[f["trip_id"]] = f["end_time"]
        added = {r["date"] for r in self.t["calendar_dates"] if r["exception_type"] == 1}
        self.assertEqual(added, {"20261225", "20270101", "20270111"})


if __name__ == "__main__":
    unittest.main()
