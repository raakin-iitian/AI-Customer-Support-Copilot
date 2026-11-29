# Python Network Monitoring Tool

A small Python networking project that checks a user-specified host, resolves its IP address, measures ICMP ping latency when the system permits it, checks selected TCP ports, and records results in CSV.

## Networking concepts demonstrated
- DNS hostname resolution
- IP addresses
- ICMP reachability using the system ping utility
- TCP connection checks and common service ports
- Latency and basic monitoring logs

## Requirements
- Python 3.9+
- No third-party Python packages required
- The system ping utility must be available for ICMP checks

## Run

From this directory:

```bash
python3 network_monitor.py example.com
```

Check selected TCP ports:

```bash
python3 network_monitor.py example.com --ports 22 80 443
```

Change the number of ping attempts:

```bash
python3 network_monitor.py example.com --count 4 --ports 80 443
```

Results are appended to `network_log.csv` in the current directory.

## Example
The output includes the hostname, resolved IP address, ping status and average latency (if ICMP is permitted), plus the connection status of each selected TCP port.

## Safety and scope
Only monitor hosts you own or have permission to test. This tool checks only the single hostname you explicitly provide and the ports you explicitly select. It is not a network scanner or a security testing tool. Firewalls may block ping or TCP connections even when a host is otherwise online.

## Possible extensions
- Periodic monitoring
- Export a summary report
- Add a small Streamlit dashboard
- Alert when a monitored service becomes unavailable
