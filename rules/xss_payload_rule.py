"""Rule 1 (XSS Payload): Flags requests containing script/event-handler XSS patterns."""

import re

DESCRIPTION = (
    "Detects XSS-like script tags (literal or URL-encoded), javascript: URIs, "
    "or inline event handlers in logged request paths."
)

XSS_PATTERN = re.compile(
    r"(%3c|<)\s*script\b|javascript\s*:|\bon(error|onload|mouseover|focus)\s*=",
    re.IGNORECASE,
)


def match_line(line: str) -> bool:
    return bool(XSS_PATTERN.search(line))