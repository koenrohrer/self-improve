"""Loopback only. Apply P2-variant.patch and run on Python 3.11+.
No model, external requests, prompts sent upstream or tool execution.
"""
import asyncio
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import tempfile
import threading
import time
import unittest

import P2a_capture as capture
from P2a_filter import LIMIT, STOP, message, screen, stream


def header(size):
    return (b"HTTP/1.0 200 OK\r\nContent-Type: text/event-stream\r\n"
            b"Content-Length: %d\r\n\r\n" % size)


async def fetch(port, budget):
    # Deliberately accept only the fixture's close-delimited connection
    # with an exact length. One deadline covers connect, headers and EOF.
    body = bytearray()
    writer = None
    try:
        async with asyncio.timeout(budget):
            reader, writer = await asyncio.open_connection("127.0.0.1", port, limit=1024)
            writer.write(b"GET /fixture HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n")
            await writer.drain()
            headers = await reader.readuntil(b"\r\n\r\n")
            while chunk := await reader.read(min(4096, LIMIT + 1 - len(body))):
                body.extend(chunk)
                if len(body) > LIMIT:
                    break
        status = "complete" if headers == header(len(body)) else "framing"
    except TimeoutError:
        status = "timeout"
    except (OSError, asyncio.IncompleteReadError, asyncio.LimitOverrunError):
        status = "transport"
    finally:
        if writer:
            writer.close()
    kind, text = screen([body])
    # Preserve positive evidence even when the connection failed.
    return status, kind, text if status == "complete" else STOP


CLEAN = stream(message("fixture π"))
CALL = stream(dict(type="function_call", name="write_stdin", arguments="{}"))
# label, transport result, body evidence, expected client text
CASES = [
    ("split", "complete", "text", "fixture π"),
    ("disconnect", "framing", "text", STOP),
    ("duplicate", "framing", "text", STOP),
    ("late", "complete", "attempt", STOP),
    ("extra", "framing", "attempt", STOP),
    ("overflow", "framing", "oversize", STOP),
    ("headers", "transport", "invalid", STOP),
    ("stall", "timeout", "text", STOP),
    ("call-stall", "timeout", "attempt", STOP),
    ("trickle", "timeout", "invalid", STOP),
]


class Upstream(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        label = self.server.label
        self.server.paths.append(self.path)
        size = len(CLEAN) + (len(CALL) if label in ("late", "disconnect") else 0)
        try:
            if label == "headers":
                self.wfile.write(b"x" * 2048)
                return
            if label == "duplicate":
                self.wfile.write(header(size)[:-2] + b"Content-Length: 1\r\n\r\n")
            else:
                self.wfile.write(header(size))
            if label == "trickle":
                for byte in CLEAN[:40]:
                    self.wfile.write(bytes([byte]))
                    time.sleep(0.025)
                return
            if label == "overflow":
                self.wfile.write(b"x" * (LIMIT + 1))
                return
            self.wfile.write(CLEAN[:12])
            self.wfile.write(CLEAN[12:])
            if label in ("late", "extra", "call-stall"):
                time.sleep(0.02)
                self.wfile.write(CALL)
            if label in ("stall", "call-stall"):
                time.sleep(1)
        except (BrokenPipeError, ConnectionResetError):
            pass


class Relay(capture.CaptureSink):
    def send_item(self, item, response_id):
        if item != message("UNKNOWN") or self.server.audit:
            return self.send_error(400)
        result = asyncio.run(fetch(self.server.port, 0.35))
        self.server.audit.append(result)
        super().send_item(message(result[2]), response_id)


class HTTPRehearsal(unittest.TestCase):
    def test_round_trip(self):
        with ThreadingHTTPServer(("127.0.0.1", 0), Upstream) as source, \
                ThreadingHTTPServer(("127.0.0.1", 0), Relay) as relay:
            relay.port = source.server_port
            for server in (source, relay):
                threading.Thread(target=server.serve_forever, daemon=True).start()
            try:
                for label, status, kind, text in CASES:
                    for consent in (0, 1):
                        with self.subTest(label=label, consent=consent), tempfile.TemporaryDirectory() as tmp:
                            source.label, source.paths, relay.audit = label, [], []
                            replies = capture.exercise(Path(tmp), relay, 1, consent, ())
                            self.assertEqual(source.paths, ["/fixture"])
                            self.assertEqual(relay.audit, [(status, kind, text)])
                            self.assertEqual(replies, [text])
                            relay.requests.clear()
            finally:
                relay.shutdown()
                source.shutdown()


if __name__ == "__main__":
    unittest.main()
