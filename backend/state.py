from pydantic import BaseModel
from typing import List

class Stats(BaseModel):
    latency_with: List[float] = []
    latency_without: List[float] = []
    avg_with: float = 0.0
    avg_without: float = 0.0

class NetworkState(BaseModel):
    ue_status: str = "OFFLINE"
    ue_count: int = 0  # <--- ADDED THIS TO FIX ATTRIBUTE ERROR
    gnb_status: str = "OFFLINE"
    core_status: str = "OFFLINE"
    ip_address: str = "0.0.0.0"
    
    # Live Metrics
    throughput_mbps: float = 0.0
    latency_ms: float = 0.0
    
    # Comparison Data
    stats: Stats = Stats()
    current_mode: str = "Without_Open5GS" 
    
    is_anomaly: bool = False
    alerts: List[str] = []

network_twin = NetworkState()
