MAX_HOURS = 38


def days_off(person):
    return person["off"].split("/") if person["off"] else []


def can_work(person, shift, hours, length):
    if shift["day"] in days_off(person):
        return False
    if shift["skill"] and shift["skill"] != person["skill"]:
        return False
    return hours[person["name"]] + length <= min(MAX_HOURS, int(person["max_hours"]))
