# IPv4 Address Plan Auditor

An offline pre-change check for overlapping IPv4 allocations, malformed VLAN or subnet values, and unusable gateway addresses. It does not connect to devices or generate traffic.

## Run the lab

From this directory with Python 3.11 or newer:

    python audit.py sample.csv
    python -m unittest -v

The synthetic example intentionally flags two issues: the second subnet overlaps the first, and its gateway is the subnet's network address. Exit codes: 0 clean, 1 validation findings, 2 unreadable or malformed CSV or command usage error.

Provide a UTF-8 CSV with columns `site,vlan,cidr,gateway`. Enter a network address with prefix length, not a host address. The checker allows endpoints of /31 and /32 for address membership; it does not verify gateway suitability for a particular topology. Audit isolated routing domains separately, because overlap is checked across all rows. In a change review, flag the conflicting rows and confirm the intended allocation before any deployment.
