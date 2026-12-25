const test = require("node:test");
const assert = require("node:assert/strict");
const stock = require("../src/routes/stock");

const url = (p) => new URL(p, "http://localhost");

test("known product", () => {
  const out = stock("GET", url("/stock/LMP-204"));
  assert.equal(out.status, 200);
  assert.equal(out.body.north, 14);
});

test("unknown product", () => {
  assert.equal(stock("GET", url("/stock/NOPE")).status, 404);
});
