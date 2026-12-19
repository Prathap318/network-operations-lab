"""Validate a local IPv4 allocation CSV without contacting any devices."""
import argparse
import csv
import ipaddress
from itertools import combinations
from pathlib import Path

FIELDS = ("site", "vlan", "cidr", "gateway")


def audit(stream):
    rows = csv.DictReader(stream, strict=True)
    if tuple(rows.fieldnames or ()) != FIELDS:
        return ["Expected CSV header: " + ",".join(FIELDS)]
    issues, allocations = [], []
    for row in rows:
        line = rows.line_num
        if None in row or any(not row[k] or not row[k].strip() for k in FIELDS):
            issues.append(f"Line {line}: expected four non-empty fields")
            continue
        site, vlan, cidr, gateway = (row[k].strip() for k in FIELDS)
        if not (vlan.isascii() and vlan.isdecimal() and len(vlan) <= 4 and 1 <= int(vlan) <= 4094):
            issues.append(f"Line {line}: VLAN must be an integer from 1 to 4094")
        try:
            prefix = cidr.rpartition("/")[2]
            if "/" not in cidr or not (prefix.isascii() and prefix.isdecimal()):
                raise ValueError
            subnet = ipaddress.IPv4Network(cidr, strict=True)
        except ValueError:
            issues.append(f"Line {line}: invalid IPv4 network: {cidr}")
            continue
        allocations.append((line, site, vlan, subnet))
        try:
            address = ipaddress.IPv4Address(gateway)
            if address not in subnet or (
                subnet.prefixlen < 31 and address in (subnet.network_address, subnet.broadcast_address)
            ):
                raise ValueError
        except ValueError:
            issues.append(f"Line {line}: gateway {gateway} is not usable in {subnet}")
    for (a, site_a, vlan_a, net_a), (b, site_b, vlan_b, net_b) in combinations(allocations, 2):
        if net_a.overlaps(net_b):
            issues.append(f"Lines {a}/{b}: overlap: {site_a} VLAN {vlan_a} {net_a} and {site_b} VLAN {vlan_b} {net_b}")
    if not allocations and not issues:
        issues.append("No allocations in CSV")
    return issues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    args = parser.parse_args()
    try:
        with args.plan.open(encoding="utf-8-sig", newline="") as stream:
            issues = audit(stream)
    except (OSError, UnicodeError, csv.Error) as exc:
        parser.exit(2, f"Could not read plan: {exc}\n")
    for issue in issues:
        print(issue)
    print(f"{len(issues)} issue(s)" if issues else "Plan passed")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
