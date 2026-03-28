import re

def parse_line(line: str):
    updates = {}
    
    # 1. Connection Detection (Lowercase for safety)
    line_lower = line.lower()
    if "successful" in line_lower or "uesimtun0" in line_lower:
        updates['ue_status'] = "REGISTERED"
        updates['ue_count'] = 1
        updates['core_status'] = "HEALTHY"

    if "deregistered" in line_lower or "failure" in line_lower:
        updates['ue_status'] = "OFFLINE"
        updates['ue_count'] = 0
        updates['core_status'] = "OFFLINE"

    # 2. Latency: Matches "Latency: 5.20 ms" or "latency: 5.20ms"
    line_lower = line.lower()

    # Improved Latency Regex: Matches "latency", "rtt", or "time=" (from ping)
    # Handles: "Latency: 12.5 ms", "time=12.5 ms", "rtt=12.5ms"
    lat_match = re.search(r'(?:latency|rtt|time)[:=]\s*([\d.]+)', line_lower)
    if lat_match:
        updates['latency_ms'] = float(lat_match.group(1))

    # Improved Throughput Regex
    thr_match = re.search(r'(?:throughput|speed)[:=]\s*([\d.]+)', line_lower)
    if thr_match:
        updates['throughput_mbps'] = float(thr_match.group(1))
                   
    return updates
