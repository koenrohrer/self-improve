import { tierFor, pointsToNext, voucherValue } from "./points.mjs";

const api = "/api/card";
const $ = (s) => document.querySelector(s);

async function load() {
  const res = await fetch(api);
  const card = await res.json();
  $("#balance").textContent = card.points + " points";
  $("#tier").textContent = tierFor(card.points) + ", " + pointsToNext(card.points) + " to go";
  for (const v of card.vouchers) {
    const li = document.createElement("li");
    li.innerHTML = v.title + " - " + voucherValue(v.points) + " EUR";
    $("#vouchers").append(li);
  }
}

$("#redeem").addEventListener("submit", async (e) => {
  e.preventDefault();
  const code = e.target.code.value;
  const res = await fetch(api + "/redeem", { method: "POST", body: JSON.stringify({ code }) });
  $("#message").textContent = res.ok ? "Voucher redeemed" : "Something went wrong";
});

load();
