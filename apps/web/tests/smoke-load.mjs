const APP_URL = process.env.APP_URL ?? "http://127.0.0.1:3000";

const response = await fetch(APP_URL);
if (!response.ok) {
  throw new Error(`Expected app to load, got status ${response.status}`);
}

const html = await response.text();
if (!html.includes("Delta-Neutral LP Control Room")) {
  throw new Error("Expected landing headline not found in rendered HTML");
}

console.log("Frontend smoke test passed");
