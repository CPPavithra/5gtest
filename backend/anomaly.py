# anomaly.py
from state import network_twin

def check_for_anomalies():
    alerts = []
    is_anomaly = False

    # Scenario 1: Connection Loss
    if network_twin.ue_status == "REGISTERED" and network_twin.throughput_mbps == 0:
        alerts.append("CRITICAL: UE Registered but zero throughput (Black Hole)")
        is_anomaly = True

    # Scenario 2: Latency Spike
    if network_twin.latency_ms > 100:
        alerts.append("WARNING: High Latency detected (>100ms)")
        is_anomaly = True

    # Update the global state
    network_twin.is_anomaly = is_anomaly
    network_twin.alerts = alerts
    return is_anomaly
