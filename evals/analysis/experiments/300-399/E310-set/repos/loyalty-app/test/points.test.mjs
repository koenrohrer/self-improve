import test from "node:test";
import assert from "node:assert/strict";
import { tierFor, pointsToNext } from "../src/points.mjs";

test("tierFor", () => {
  assert.equal(tierFor(0), "Basic");
  assert.equal(tierFor(700), "Silver");
});

test("pointsToNext", () => {
  assert.equal(pointsToNext(450), 50);
});
