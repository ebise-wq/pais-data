// The visitor's country, for the homepage's "ME/CFS in <country>" link: the two-letter code Vercel reads from the
// request's IP address (x-vercel-ip-country). Nothing is stored or logged; the answer is never cached.
module.exports = (req, res) => {
  const c = String(req.headers["x-vercel-ip-country"] || "").toUpperCase();
  res.setHeader("Cache-Control", "no-store");
  res.setHeader("Content-Type", "application/json");
  res.end(JSON.stringify({ country: /^[A-Z]{2}$/.test(c) ? c : null }));
};
