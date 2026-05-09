const express = require('express');
const app = express();
const PORT = 3000;

// Minimal mock data
const items = Array.from({ length: 50 }, (_, i) => ({ id: i + 1, name: `Item ${i + 1}` }));

// The stateful data for pagination
const encodeToken = (data) => Buffer.from(JSON.stringify(data)).toString("base64");
const decodeToken = (token) => {
  try { return JSON.parse(Buffer.from(token, "base64").toString()); }
  catch (e) { return null; }
};

// Simple Logging Middleware
app.use((req, res, next) => {
  res.on('finish', () => {
    console.log(`[${new Date().toLocaleTimeString()}] ${req.method} ${req.url} - ${res.statusCode}`);
  });
  next();
});

app.use(express.static('public'));

// Product endpoint for pagination
app.get("/products", (req, res) => {
  let { continuation_token, limit = 5 } = req.query;
  limit = parseInt(limit);

  let lastId = 0;
  // Decode the continuation token if it exists
  if (continuation_token) {
    const state = decodeToken(continuation_token);
    if (!state) return res.status(400).json({ error: "Invalid token" });
    lastId = state.lastId;
  }

  const results = items.filter(i => i.id > lastId).slice(0, limit);
  const nextToken = results.length === limit
    ? encodeToken({ lastId: results[results.length - 1].id })
    : null;

  res.json({ products: results, continuation_token: nextToken });
});

app.listen(PORT, () => {
  console.log(`Server starting on http://localhost:${PORT}`);
});
