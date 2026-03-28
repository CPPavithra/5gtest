export async function fetchTwinData() {
  try {
    const res = await fetch("http://localhost:8000/state");
    return await res.json();
  } catch {
    return {
      ue_count: 0,
      throughput: 0,
      latency: 0,
      core_status: "DOWN",
    };
  }
}
