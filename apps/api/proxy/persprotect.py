"""Local policy for the PersProtect Chrome hostname check, never general prompts."""

import re

# Unpacked installs have path-dependent IDs. Origin only selects the anonymous
# request format here and must never be treated as proof of identity.
CHROME_ORIGIN = re.compile(rb"chrome-extension://[a-p]{32}")
QUESTIONS = {
    "risk": {
        "type": "choice",
        "instructions": "Does this hostname suggest phishing or malware?",
        "criteria": {"safe": "No clear threat", "unsafe": "Likely phishing or malware"},
    }
}
# Only the main domain admits subdomains. GitHub Pages is shared hosting.
FIRST_PARTY = re.compile(
    r"(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)*persprotect\.com\.?"
    r"|pers-protect\.github\.io\.?",
    re.IGNORECASE | re.ASCII,
)


def skip_hostname_check(scope, data):
    if scope["query_string"] or set(data) != {"state", "model", "questions"}:
        return False
    headers = scope["headers"]
    origins = [v for k, v in headers if k.lower() == b"origin"]
    if len(origins) != 1 or not CHROME_ORIGIN.fullmatch(origins[0]):
        return False
    if any(k.lower() == b"authorization" for k, _ in headers):
        return False
    host = data["state"]
    return (
        data["model"] == "jev-latest"
        and data["questions"] == QUESTIONS
        and isinstance(host, str)
        and len(host.removesuffix(".")) <= 253
        and FIRST_PARTY.fullmatch(host) is not None
    )
