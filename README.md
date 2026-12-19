# Network Operations Lab

Hands-on Python projects for practicing L1 NOC troubleshooting and incident response. No external packages are required. Use Python 3.11 or later to run the projects.

| Project | What you'll practice |
| --- | --- |
| [Network Health Monitor](network-health-monitor/) | Separate DNS, TCP and HTTP failures for one authorized service. Run the loopback demo and record checks in a CSV. |
| [Incident Triage Lab](incident-triage-lab/) | Deduplicate alerts, group related signals, prioritize incidents, and write a shift handoff using synthetic data. |
| [IPv4 Address Plan Auditor](ipv4-address-plan-auditor/) | Catch overlapping subnets and invalid gateways before a change. |
| [Interface Capacity Report](interface-capacity-report/) | Calculate utilization and error changes from exported counters without polling devices. |

## Quick start

```sh
cd incident-triage-lab
python triage.py demo/events.csv
python -m unittest -v
```

See the [monitor demo](network-health-monitor/#run-the-local-demo) for a local healthy check and an intentional HTTP failure. From the monitor directory, run `python -m unittest -v` to run its tests.

These are learning labs, not production monitoring. Check only services you own or are authorized to monitor.
