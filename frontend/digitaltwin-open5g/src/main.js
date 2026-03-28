import { fetchTwinData } from "./api";
import { initCharts, updateCharts } from "./charts";
import "./styles.css";

// Elements - Metric Cards
const ueEl = document.getElementById("ueCount");
const throughputEl = document.getElementById("throughput");
const latencyEl = document.getElementById("latency");
const statusEl = document.getElementById("coreStatus");

// Elements - Comparison Table
const tableAvgWithoutEl = document.getElementById("tableAvgWithout");
const tableAvgWithEl = document.getElementById("tableAvgWith");
const latencyImpEl = document.getElementById("latencyImp");

// Elements - UI Indicators
const modeDisplay = document.getElementById("currentModeDisplay");
const alertBox = document.getElementById("alertBox");
const alertMessage = document.getElementById("alertMessage");

// Buttons
const btnBaseline = document.getElementById("btnBaseline");
const btnOptimized = document.getElementById("btnOptimized");

initCharts();

/**
 * Updates the Dashboard UI with data from the FastAPI Backend
 */
async function updateUI() {
  const data = await fetchTwinData();

  if (!data) return;

  // 1. Update Primary Metric Cards
  ueEl.textContent = data.ue_count ?? 0;
  throughputEl.textContent = (data.throughput || 0).toFixed(2);
  latencyEl.textContent = (data.latency || 0).toFixed(2);

  // 2. Update Comparison Table
  if (data.stats) {
    const avgWithout = data.stats.avg_without || 0;
    const avgWith = data.stats.avg_with || 0;

    tableAvgWithoutEl.textContent = avgWithout.toFixed(2);
    tableAvgWithEl.textContent = avgWith.toFixed(2);

    // Calculate % Improvement
    if (avgWithout > 0 && avgWith > 0) {
      const improvement = ((avgWithout - avgWith) / avgWithout) * 100;
      latencyImpEl.textContent = improvement.toFixed(1) + "%";
      latencyImpEl.style.color = improvement > 0 ? "#22c55e" : "#ef4444";
    } else {
      latencyImpEl.textContent = "0%";
      latencyImpEl.style.color = "#64748b"; // Gray
    }
  }

  // 3. Update Core Status
  const currentStatus = data.core_status || "OFFLINE";
  statusEl.textContent = currentStatus;
  
  if (currentStatus === "HEALTHY") {
    statusEl.style.color = "#22c55e"; // Green
  } else {
    statusEl.style.color = "#ef4444"; // Red
  }

  // 4. SYNC BUTTON STATE WITH BACKEND
  // This ensures if the backend resets, the UI matches
  if (data.current_mode) {
      modeDisplay.textContent = data.current_mode;
      btnBaseline.classList.toggle("active", data.current_mode === "Without_Open5GS");
      btnOptimized.classList.toggle("active", data.current_mode === "With_Open5GS_QoS");
  }

  // 5. Update Charts
  updateCharts(data);
}

/**
 * Sends POST commands to the backend
 * Now uses clean query params that match the FastAPI endpoint signature
 */
async function sendCommand(endpoint, mode = null) {
  try {
    let url = `http://localhost:8000/${endpoint}`;
    
    // If toggling, append the query param exactly as FastAPI expects it
    if (mode) {
        url += `?mode=${mode}`;
    }

    const response = await fetch(url, { method: "POST" });
    const result = await response.json();
    console.log(`Command [${endpoint}] Success:`, result);
    
    // Force immediate UI update to feel responsive
    if (endpoint === "clear-history") {
      updateUI();
    }
    
    // Manually update buttons instantly for better UX
    if (mode) {
        modeDisplay.textContent = mode;
        btnBaseline.classList.toggle("active", mode === "Without_Open5GS");
        btnOptimized.classList.toggle("active", mode === "With_Open5GS_QoS");
    }

  } catch (error) {
    console.error(`Command [${endpoint}] Failed:`, error);
  }
}

// Attach Event Listeners
document.addEventListener("DOMContentLoaded", () => {
  // Mode Selection - Pass the EXACT string the backend expects
  btnBaseline.onclick = () => sendCommand("toggle-mode", "Without_Open5GS");
  btnOptimized.onclick = () => sendCommand("toggle-mode", "With_Open5GS_QoS");
  
  // History Management
  document.getElementById("btnClear").onclick = () => sendCommand("clear-history");
});

// Run UI refresh loop every second
setInterval(updateUI, 1000);
