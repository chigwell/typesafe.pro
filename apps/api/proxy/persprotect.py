"""Local policy for the PersProtect Chrome hostname check, never general prompts."""

import re

ORIGIN = b"chrome-extension://aoeneaphimjaglnbhnikiemlblcenfhe"
QUESTIONS = {
    "risk": {
        "type": "choice",
        "instructions": "Does this hostname suggest phishing or malware?",
        "criteria": {"safe": "No clear threat", "unsafe": "Likely phishing or malware"},
    }
}
FIRST_PARTY = re.compile(
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*persprotect\.com\.?",
    re.IGNORECASE | re.ASCII,
)


def skip_hostname_check(scope, data):
    if scope["query_string"] or set(data) != {"state", "model", "questions"}:
        return False
    headers = scope["headers"]
    origins = [v for k, v in headers if k.lower() == b"origin"]
    if origins != [ORIGIN] or any(k.lower() == b"authorization" for k, _ in headers):
        return False
    host = data["state"]
    return (
        data["model"] == "jev-latest"
        and data["questions"] == QUESTIONS
        and isinstance(host, str)
        and len(host.removesuffix(".")) <= 253
        and FIRST_PARTY.fullmatch(host) is not None
    )
