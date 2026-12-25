def line(shift, names):
    missing = int(shift["needed"]) - len(names)
    people = ", ".join(names + ["OPEN"] * missing)
    return f"{shift['day']} {shift['start']}-{shift['end']} {shift['skill'] or 'any'}: {people}"


def totals(plan):
    out = {}
    for shift, names in plan:
        for n in names:
            out[n] = out.get(n, 0) + int(shift["end"]) - int(shift["start"])
    return out
