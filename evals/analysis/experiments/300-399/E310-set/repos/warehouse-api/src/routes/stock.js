const levels = {
  "LMP-204": { north: 14, harbour: 3 },
  "RUG-011": { north: 0, harbour: 22 },
  "CHR-530": { north: 6, harbour: 0 },
};

module.exports = function stock(method, url, data) {
  const sku = url.pathname.split("/")[2];
  const level = levels[sku];
  if (!level) return { status: 404, body: { error: "unknown product" } };
  if (method === "GET") return { status: 200, body: { sku, ...level } };
  if (method === "PATCH") {
    level[data.warehouse] = data.units;
    return { status: 200, body: { sku, ...level } };
  }
  return { status: 405, body: { error: "method not allowed" } };
};
