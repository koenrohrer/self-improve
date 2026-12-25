const TIERS = [
  { name: "Basic", from: 0 },
  { name: "Silver", from: 500 },
  { name: "Gold", from: 2000 },
];

export function tierFor(points) {
  return TIERS.filter((t) => points >= t.from).pop().name;
}

export function pointsToNext(points) {
  const next = TIERS.find((t) => t.from > points);
  return next ? next.from - points : 0;
}

export function voucherValue(points) {
  return Math.floor(points / 100);
}

export function expiresOn(earned) {
  const d = new Date(earned);
  d.setMonth(d.getMonth() + 18);
  return d;
}
