import asyncio
from state import network_twin
from log_parser import parse_line

# Update to accept a 'mode_tag' so we know which stat to update
async def tail_logs(file_path, mode_tag):
    while True:
        try:
            with open(file_path, 'r') as f:
                f.seek(0, 2)
                while True:
                    line = f.readline()
                    if not line:
                        await asyncio.sleep(0.1)
                        continue
                    process_updates(parse_line(line), mode_tag)
        except FileNotFoundError:
            await asyncio.sleep(1)

def process_updates(updates, mode_tag):
    if not updates or 'latency_ms' not in updates: return
    val = updates['latency_ms']
    
    s = network_twin.stats
    
    # Update the specific stats list regardless of what is displayed
    if mode_tag == "optimized":
        if val < 400: # Filter errors
            s.latency_with.append(val)
            s.avg_with = round(sum(s.latency_with[-10:])/len(s.latency_with[-10:]), 2)
            
            # If dashboard is in 5G mode, update the Live Cards immediately
            if network_twin.current_mode == "With_Open5GS_QoS":
                network_twin.latency_ms = val
                network_twin.throughput_mbps = updates.get('throughput_mbps', 0)

    elif mode_tag == "baseline":
        s.latency_without.append(val)
        s.avg_without = round(sum(s.latency_without[-10:])/len(s.latency_without[-10:]), 2)
        
        # If dashboard is in Standard mode, update the Live Cards immediately
        if network_twin.current_mode != "With_Open5GS_QoS":
            network_twin.latency_ms = val
            network_twin.throughput_mbps = updates.get('throughput_mbps', 0)
