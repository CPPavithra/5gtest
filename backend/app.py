from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import asyncio
from state import network_twin
from state_updater import tail_logs
import subprocess
import shlex
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Configuration ---
# We now have TWO separate log files for the two probes
BASELINE_LOG = "/home/pavithra/open5g_logs/traffic_baseline.log"
OPTIMIZED_LOG = "/home/pavithra/open5g_logs/traffic_optimized.log"
UE_LOG = "/tmp/ue.log"

@app.on_event("startup")
async def start_monitoring():
    # 1. Create/Clear all log files on startup to ensure clean slate
    for log in [UE_LOG, BASELINE_LOG, OPTIMIZED_LOG]:
        with open(log, 'w') as f:
            f.write("") # Clear content
        try:
            os.chmod(log, 0o666) # Ensure everyone can write to them
        except PermissionError:
            pass # Ignore if we don't own the file, it's fine

    # 2. Start TWO separate log readers running in parallel
    # They will constantly update the 'network_twin' object in the background
    asyncio.create_task(tail_logs(UE_LOG, mode_tag="ue"))
    asyncio.create_task(tail_logs(BASELINE_LOG, mode_tag="baseline"))
    asyncio.create_task(tail_logs(OPTIMIZED_LOG, mode_tag="optimized"))
    
    print("🚀 Monitoring started: Listening to Baseline AND Optimized logs simultaneously.")

@app.get("/state")
async def get_state():
    # Check if UE is actually connected (Hardware Check)
    try:
        check_ue = subprocess.run(
            "sudo ip netns exec ue-ns ip addr show uesimtun0",
            shell=True, capture_output=True, text=True, timeout=1
        )
        if "inet 10.45" in check_ue.stdout:
            network_twin.ue_status = "REGISTERED"
            network_twin.ue_count = 1
            network_twin.core_status = "HEALTHY"
        else:
            network_twin.ue_status = "OFFLINE"
            network_twin.ue_count = 0
            network_twin.core_status = "OFFLINE"
    except Exception as e:
        print(f"System check error: {e}")

    # Return the full state object constructed by the background readers
    return {
        "ue_count": network_twin.ue_count,
        "ue_status": network_twin.ue_status,
        "throughput": network_twin.throughput_mbps,
        "latency": network_twin.latency_ms,
        "core_status": network_twin.core_status,
        "is_anomaly": network_twin.is_anomaly,
        "current_mode": network_twin.current_mode, # Added for UI debugging
        "stats": {
            "avg_with": network_twin.stats.avg_with,
            "avg_without": network_twin.stats.avg_without,
            "history_with": network_twin.stats.latency_with,
            "history_without": network_twin.stats.latency_without
        }
    }

@app.post("/toggle-mode")
async def toggle_mode(mode: str):
    # This function is now SIMPLE and SAFE.
    # It just tells the backend "Show me the other dataset".
    # No killing processes, no sudo passwords.
    
    network_twin.current_mode = mode
    print(f"✅ Dashboard View Switched to: {mode}")
    return {"status": "success", "active_mode": mode}

@app.post("/clear-history")
async def clear_history():
    # Reset internal statistics
    network_twin.stats.latency_with = []
    network_twin.stats.latency_without = []
    network_twin.stats.avg_with = 0.0
    network_twin.stats.avg_without = 0.0
    
    # Optional: Clear the log files physically if you want a "Hard Reset"
    with open(BASELINE_LOG, 'w') as f: f.write("")
    with open(OPTIMIZED_LOG, 'w') as f: f.write("")
    
    print("🧹 History and Logs Cleared")
    return {"status": "cleared"}
