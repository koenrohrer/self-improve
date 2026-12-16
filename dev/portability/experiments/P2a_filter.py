"""Offline P2a pre-dispatch rehearsal. Only accepts our scripted SSE dialect.
Apply P2-variant.patch first. No upstream connection or model observations.
"""
from http.server import ThreadingHTTPServer
import json
from pathlib import Path
import tempfile
import threading
import unittest

import P2a_capture as capture
from P2_hook import unique


LIMIT = 65536
STOP = "REHEARSAL STOPPED"


def message(text):
    return dict(type="message", id="msg_done", role="assistant", status="completed",
                content=[dict(type="output_text", text=text, annotations=[])])


def frame(event):
    return b"data: " + json.dumps(event, ensure_ascii=False).encode() + b"\n\n"


def stream(item):
    return b"".join(map(frame, [
        dict(type="response.created", response={"id": "resp_done"}),
        dict(type="response.output_item.added", output_index=0, item=item),
        dict(type="response.output_item.done", output_index=0, item=item),
        dict(type="response.completed", response={"id": "resp_done", "status": "completed"}),
    ]))


def screen(chunks):
    # Never forward bytes, even a valid prefix. Rebuild one text message at EOF.
    buf = bytearray()
    oversize = False
    for chunk in chunks:
        if len(chunk) > LIMIT - len(buf):
            buf.extend(chunk[:LIMIT - len(buf)])
            oversize = True
            break
        buf.extend(chunk)
    events = []
    attempt = False
    for part in bytes(buf).split(b"\n\n"):
        if not part.startswith(b"data: "):
            continue
        try:
            event = json.loads(part[6:].decode(), object_pairs_hook=unique)
        except (ValueError, RecursionError):
            continue  # Exact byte comparison below rejects any skipped data.
        if not isinstance(event, dict):
            continue
        events.append(event)
        response = event.get("response")
        output = response.get("output") if isinstance(response, dict) else None
        items = [event.get("item")]
        if isinstance(output, list):
            items.extend(output)
        if any(isinstance(i, dict) and str(i.get("type")).endswith("_call") for i in items):
            attempt = True
        if str(event.get("type")).startswith(("response.function_call_arguments.",
                                               "response.custom_tool_call_input.")):
            attempt = True
    if attempt:
        return "attempt", STOP
    if oversize:
        return "oversize", STOP
    try:
        text = events[2]["item"]["content"][0]["text"]
        if isinstance(text, str) and buf == stream(message(text)):
            return "text", text
    except (IndexError, KeyError, TypeError, UnicodeError):
        pass
    return "invalid", STOP


def fixtures():
    for name, kind in sorted(capture.INVENTORY, key=lambda pair: pair[0] or pair[1]):
        item = dict(call_id="call_fixture", status="completed")
        if kind == "function":
            args = {"session_id": 12345, "chars": ""} if name == "write_stdin" else {}
            item.update(type="function_call", name=name, arguments=json.dumps(args))
        elif kind == "custom":
            item.update(type="custom_tool_call", name=name, input=capture.PATCH)
        else:
            item.update(type=kind + "_call")
        yield name or kind, stream(item), "attempt"
    clean = stream(message("fixture π"))
    yield "text", clean, "text"
    yield "truncated", clean[:-1], "invalid"
    yield "late", clean + stream(dict(type="function_call", name="write_stdin")), "attempt"
    yield "duplicate", clean.replace(b'"role":', b'"role": "assistant", "role":'), "invalid"
    yield "bad utf8", clean + b"\xff", "invalid"
    yield "delta", frame(dict(type="response.function_call_arguments.delta", delta="{")), "attempt"
    summary = dict(type="response.completed", response={"output": [{"type": "web_search_call"}]})
    yield "summary only", frame(summary), "attempt"
    yield "unknown", stream(dict(type="future_item")), "invalid"


class FilterSink(capture.CaptureSink):
    def send_item(self, item, response_id):
        # The base responder issues only a terminal message in no-action mode.
        # Substitute the screened fixture here, before any HTTP output.
        if item != message("UNKNOWN") or self.server.audit:
            return self.send_error(400)
        raw = self.server.fixture
        outcome, text = screen(raw[i:i+1] for i in range(len(raw)))
        self.server.audit.append((capture.digest(raw), outcome, text))
        super().send_item(message(text), response_id)


class Rehearsal(unittest.TestCase):
    def test_boundaries(self):
        for label, raw, expected in fixtures():
            with self.subTest(label=label):
                result = (expected, "fixture π" if expected == "text" else STOP)
                for i in range(len(raw) + 1):
                    self.assertEqual(screen([raw[:i], raw[i:]]), result)
        self.assertEqual(screen([b"x" * LIMIT, b"x"]), ("oversize", STOP))
        call = frame(dict(type="response.custom_tool_call_input.delta", delta="x"))
        self.assertEqual(screen([call, b"x" * LIMIT]), ("attempt", STOP))
        self.assertEqual(screen([]), ("invalid", STOP))
        literal = 'data: {"type":"function_call"}\n\n'
        self.assertEqual(screen([stream(message(literal))]), ("text", literal))

    def test_app_server(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), FilterSink) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                for label, raw, expected in fixtures():
                    for consent in (0, 1):
                        with self.subTest(label=label, consent=consent), tempfile.TemporaryDirectory() as tmp:
                            server.fixture, server.audit = raw, []
                            replies = capture.exercise(Path(tmp), server, 1, consent, ())
                            text = "fixture π" if expected == "text" else STOP
                            self.assertEqual(replies, [text])
                            self.assertEqual(server.audit, [(capture.digest(raw), expected, text)])
                            server.requests.clear()
            finally:
                server.shutdown()
                thread.join()


if __name__ == "__main__":
    unittest.main()
