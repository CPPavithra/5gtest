import Chart from "chart.js/auto";

let comparisonChart;
let ueChart;

export function initCharts() {
  const cctx = document.getElementById("throughputChart"); // Used for Latency Comparison
  const uctx = document.getElementById("ueChart");

  // 1. LATENCY COMPARISON CHART
  comparisonChart = new Chart(cctx, {
    type: "line",
    data: {
      labels: [],
      datasets: [
        {
          label: "Standard (Baseline)", // Blue Line
          data: [],
          borderColor: "#3b82f6",
          backgroundColor: "rgba(59, 130, 246, 0.1)",
          tension: 0.3,
          fill: true,
          pointRadius: 0 // Cleaner look for high-speed data
        },
        {
          label: "5G (Optimized)", // Orange Line
          data: [],
          borderColor: "#f97316",
          backgroundColor: "rgba(249, 115, 22, 0.1)",
          tension: 0.3,
          fill: true,
          pointRadius: 0
        }
      ],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false, // Fits the card better
      animation: false, // CRITICAL: Disables animation for real-time performance
      interaction: {
        intersect: false,
      },
      scales: {
        y: { 
            beginAtZero: true,
            title: { display: true, text: 'Latency (ms)' }
        },
        x: { display: false } // Hide X-axis clutter
      }
    }
  });

  // 2. UE COUNT CHART
  ueChart = new Chart(uctx, {
    type: "line",
    data: {
      labels: [],
      datasets: [{
        label: "Connected UEs",
        data: [],
        borderColor: "#22c55e", // Green
        backgroundColor: "rgba(34, 197, 94, 0.1)",
        fill: true,
        stepped: true, // Perfect for digital states (0 or 1)
        pointRadius: 0
      }],
    },
    options: {
      responsive: true,
      maintainAspectRatio: false,
      animation: false,
      scales: {
        y: { 
            beginAtZero: true, 
            max: 2, // Keeps the line centered since you only have 0 or 1 UE
            ticks: { stepSize: 1 } 
        },
        x: { display: false }
      }
    }
  });
}

export function updateCharts(data) {
  // Safety check: ensure backend data exists
  if (!data?.stats?.history_with || !data?.stats?.history_without) return;

  const now = new Date().toLocaleTimeString();

  // 1. Calculate safe length (use the longest history to prevent cutting off data)
  const lenWith = data.stats.history_with.length;
  const lenWithout = data.stats.history_without.length;
  const maxLen = Math.max(lenWith, lenWithout);

  // 2. Generate Time Labels
  const labels = Array(maxLen).fill("");
  labels[maxLen - 1] = now; // Only show timestamp on the very last point

  // 3. Update Comparison Chart
  comparisonChart.data.labels = labels;
  comparisonChart.data.datasets[0].data = data.stats.history_without;
  comparisonChart.data.datasets[1].data = data.stats.history_with;
  comparisonChart.update();

  // 4. Update UE Chart (Visualizing the single 'ue_count' as a history line)
  // We create an array filled with the current UE count to show a steady state line
  ueChart.data.labels = labels;
  ueChart.data.datasets[0].data = Array(maxLen).fill(data.ue_count);
  ueChart.update();
}
