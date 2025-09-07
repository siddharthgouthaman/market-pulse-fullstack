// Minimal fetch helper for your Lovable/React frontend
export async function fetchPrediction(form) {
  const API_URL = "http://127.0.0.1:8000"; // replace with your deployed URL
  const payload = {
    market_id: form.market_id,
    sqft: Number(form.sqft),
    floor: Number(form.floor),
    corner: form.corner ? 1 : 0,
    month: Number(form.month)
  };
  const res = await fetch(`${API_URL}/predict`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload)
  });
  if (!res.ok) throw new Error("Prediction failed");
  return await res.json();
}
