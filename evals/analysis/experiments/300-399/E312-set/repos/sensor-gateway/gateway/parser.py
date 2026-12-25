KINDS = {"T": "temp", "P": "ph", "F": "flow"}


def checksum(body):
    return sum(body.encode()) % 256


def parse(frame):
    body, _, check = frame.strip().partition("*")
    if int(check, 16) != checksum(body):
        raise ValueError("bad checksum")
    device, kind, raw = body.split(";")
    return {"device": device, "kind": KINDS[kind], "value": int(raw) / 100}
