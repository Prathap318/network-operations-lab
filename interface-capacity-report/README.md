# Interface Capacity Report

An offline NOC lab that compares exported counter snapshots, reporting average receive/transmit utilization and new interface errors. It uses simulated data, no network calls, and no external packages.

From this directory with Python 3.11 or newer:

    python report.py samples.csv
    python -m unittest -v

The example reports 10% RX, 20% TX and two new RX errors in the first minute. The next interval has a counter decrease, so no rate is inferred. Utilization is bytes moved × 8 ÷ elapsed seconds ÷ nominal link bits per second × 100, separately for each direction.

Input columns: device, interface, timestamp (ISO 8601 with time zone), speed_mbps, rx_bytes, tx_bytes, rx_errors, tx_errors. Counters are cumulative. Output is JSON, ordered by device, interface and UTC interval. A duplicate timestamp for the same interface is rejected; speed changes and counter resets/wraps are flagged without guessing a rate. Values above 100% are kept visible for investigation. Polling averages can miss brief peaks. Document the interface, interval and observed evidence before escalating; errors alone do not establish a cause.
