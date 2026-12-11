"""
Request-size cap and security headers, as plain ASGI middleware so they run
before FastAPI reads or parses anything.

Without a cap, Cloud Run accepts bodies up to 32 MB and FastAPI reads the
whole body into memory before validation — a few parallel giant requests
could exhaust a 512 MiB instance. Real chat requests are well under 2 KB.
"""

import json

MAX_BODY_BYTES = 16 * 1024

SECURITY_HEADERS = [
    (b"x-content-type-options", b"nosniff"),
    (b"x-frame-options", b"DENY"),
    (b"referrer-policy", b"no-referrer"),
    # JSON API: nothing here should ever be rendered as a page
    (b"content-security-policy", b"default-src 'none'; frame-ancestors 'none'"),
    (b"strict-transport-security", b"max-age=31536000; includeSubDomains"),
]


class _BodyTooLarge(Exception):
    pass


async def _send_413(send) -> None:
    body = json.dumps({"detail": "Request too large."}).encode()
    await send({"type": "http.response.start", "status": 413,
                "headers": [(b"content-type", b"application/json"), (b"content-length", str(len(body)).encode())]})
    await send({"type": "http.response.body", "body": body})


class LimitsMiddleware:
    def __init__(self, app, max_body: int = MAX_BODY_BYTES):
        self.app = app
        self.max_body = max_body

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)

        # Fast path: declared size too big -> reject without reading.
        for name, value in scope.get("headers", []):
            if name == b"content-length":
                try:
                    if int(value) > self.max_body:
                        return await _send_413(send)
                except ValueError:
                    return await _send_413(send)

        # Also enforce while streaming (chunked bodies have no length). Reading
        # stops at the cap; whatever error the framework then produces is
        # replaced by a clean 413.
        received = 0
        overflowed = False
        responded = False

        async def limited_receive():
            nonlocal received, overflowed
            message = await receive()
            if message["type"] == "http.request":
                received += len(message.get("body", b""))
                if received > self.max_body:
                    overflowed = True
                    raise _BodyTooLarge()
            return message

        async def send_with_headers(message):
            nonlocal responded
            if overflowed:
                if not responded:
                    responded = True
                    await _send_413(send)
                return  # drop the framework's own error response
            if message["type"] == "http.response.start":
                responded = True
                message = {**message, "headers": [*message.get("headers", []), *SECURITY_HEADERS]}
            await send(message)

        try:
            await self.app(scope, limited_receive, send_with_headers)
        except _BodyTooLarge:
            if not responded:
                responded = True
                await _send_413(send)
