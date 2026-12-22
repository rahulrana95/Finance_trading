"""Security headers on every response. Google Identity Services needs its own hosts."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import Request, Response

GSI = "https://accounts.google.com/gsi/"
CSP = "; ".join(
    (
        "default-src 'self'",
        f"script-src 'self' {GSI}client",
        f"frame-src {GSI}",
        f"connect-src 'self' {GSI}",
        f"style-src 'self' 'unsafe-inline' {GSI}style",
        "img-src 'self' data: https://*.googleusercontent.com",
        "font-src 'self'",
        "object-src 'none'",
        "base-uri 'self'",
        "frame-ancestors 'none'",
    )
)
HEADERS = {
    "Content-Security-Policy": CSP,
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Cross-Origin-Opener-Policy": "same-origin-allow-popups",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
}


async def security_headers(
    request: Request, call_next: Callable[[Request], Awaitable[Response]]
) -> Response:
    response = await call_next(request)
    for name, value in HEADERS.items():
        response.headers.setdefault(name, value)
    return response
