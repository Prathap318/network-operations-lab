"""Report rates from exported interface counters without contacting devices."""
import argparse
import csv
import json
from datetime import datetime, timezone

FIELDS = ("rx_bytes", "tx_bytes", "rx_errors", "tx_errors")
KEYS = ("device", "interface", "timestamp", "speed_mbps") + FIELDS


def summarize(rows):
    groups = {}
    for line, row in enumerate(rows, 2):
        try:
            device = row["device"].strip()
            interface = row["interface"].strip()
            stamp = datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00"))
            speed = int(row["speed_mbps"])
            counters = tuple(int(row[key]) for key in FIELDS)
            if not device or not interface or stamp.utcoffset() is None or speed <= 0 or min(counters) < 0:
                raise ValueError
            stamp = stamp.astimezone(timezone.utc)
        except (AttributeError, KeyError, TypeError, ValueError, OverflowError) as exc:
            raise ValueError(f"Line {line}: invalid identity, timestamp, speed, or counters") from exc
        group = groups.setdefault((device, interface), {})
        if stamp in group:
            raise ValueError(f"Line {line}: duplicate interface timestamp")
        group[stamp] = (speed, counters)
    for (device, interface), group in sorted(groups.items()):
        ordered = sorted(group.items())
        for (start, (old_speed, old)), (end, (speed, new)) in zip(ordered, ordered[1:]):
            seconds = (end - start).total_seconds()
            delta = [b - a for a, b in zip(old, new)]
            result = dict(device=device, interface=interface, start=start.isoformat(), end=end.isoformat(), seconds=seconds)
            if min(delta) < 0:
                result["status"] = "counter_reset_or_wrap"
            elif speed != old_speed:
                result["status"] = "speed_changed"
            else:
                result.update(status="ok", rx_pct=round(delta[0] * 800 / seconds / (speed * 1_000_000), 4),
                              tx_pct=round(delta[1] * 800 / seconds / (speed * 1_000_000), 4),
                              rx_errors=delta[2], tx_errors=delta[3])
            yield result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv_path")
    args = parser.parse_args()
    try:
        with open(args.csv_path, encoding="utf-8-sig", newline="") as stream:
            rows = csv.DictReader(stream, strict=True)
            if not rows.fieldnames or not set(KEYS).issubset(rows.fieldnames):
                raise ValueError("missing required CSV columns")
            if len(set(rows.fieldnames)) != len(rows.fieldnames):
                raise ValueError("duplicate CSV column")
            result = list(summarize(rows))
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, UnicodeError, ValueError, OverflowError, csv.Error) as exc:
        parser.exit(2, f"error: {exc}\n")


if __name__ == "__main__":
    main()
