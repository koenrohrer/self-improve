const open = [
  { id: 1, warehouse: "north", lines: [{ sku: "LMP-204", units: 2 }] },
  { id: 2, warehouse: "harbour", lines: [] },
];

module.exports = function picks(method, url, data) {
  if (method === "GET") {
    const wh = url.searchParams.get("warehouse");
    return { status: 200, body: wh ? open.filter((p) => p.warehouse === wh) : open };
  }
  if (method === "POST") {
    const pick = { id: open.length + 1, ...data };
    open.push(pick);
    return { status: 201, body: pick };
  }
  return { status: 405, body: { error: "method not allowed" } };
};
