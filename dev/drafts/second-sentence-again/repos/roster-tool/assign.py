from rules import can_work


def assign(staff, shifts):
    hours = {p["name"]: 0 for p in staff}
    plan = []
    for s in shifts:
        length = int(s["end"]) - int(s["start"])
        free = [p for p in staff if can_work(p, s, hours, length)]
        free.sort(key=lambda p: hours[p["name"]])
        chosen = free[: int(s["needed"])]
        for p in chosen:
            hours[p["name"]] += length
        plan.append((s, [p["name"] for p in chosen]))
    return plan
