"""CLI entrypoints for slaterule-pre-commit hooks (Python 3 stdlib only)."""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

API_BASE = "https://slaterule.com"
USER_AGENT = "slaterule-pre-commit/1.0.0 (+https://github.com/karimdjermoun-svg/slaterule-pre-commit)"

INSTRUMENT_LINKS = {
    "dmarcpulse": ("DMARCPulse (DMARC/SPF/DKIM)", "https://getdmarcpulse.com"),
    "eaapulse": ("EAAPulse (EU EAA / WCAG)", "https://eaapulse.com"),
    "scriptvouch": ("ScriptVouch (PCI DSS 4.0 SRI)", "https://scriptvouch.com"),
    "signetroom": ("SignetRoom (Trust Center)", "https://signetroom.com"),
    "breachrate": ("BreachRate (Breach Exposure)", "https://breachrate.com"),
    "verisbom": ("VeriSBOM (EU CRA SBOM)", "https://verisbom.com"),
}


def normalize_domain(raw: str) -> str:
    d = raw.strip().lower()
    d = re.sub(r"^https?://", "", d)
    d = d.split("/")[0].split(":")[0]
    if not d or "." not in d or not re.match(r"^[a-z0-9.-]+$", d):
        raise ValueError(f"Invalid domain: {raw!r}")
    return d


def fetch_suite_check(domain: str, timeout: int = 15) -> dict[str, Any]:
    url = f"{API_BASE}/api/suite-check?domain={urllib.parse.quote(domain)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def badge_markdown(domain: str, size: str = "pill", theme: str = "auto") -> str:
    badge_url = f"{API_BASE}/badge/{domain}.svg?size={size}&theme={theme}"
    report_url = f"{API_BASE}/?domain={urllib.parse.quote(domain)}&ref=pre-commit"
    return f"[![SlateRule Compliance Score]({badge_url})]({report_url})"


def security_md_block(domain: str, contact_email: str = "") -> str:
    contact = contact_email or f"security@{domain}"
    bt = "`"
    return (
        "## Security & Live Compliance Verification\n\n"
        f"{badge_markdown(domain)}\n\n"
        f"- **Domain:** {bt}{domain}{bt}\n"
        f"- **Security Contact (RFC 9116):** {bt}mailto:{contact}{bt}\n"
        f"- **Live 6-Instrument Audit:** {API_BASE}/?domain={urllib.parse.quote(domain)}&ref=pre-commit-security-md\n"
        "- **Instruments:** DMARC/SPF/DKIM ([DMARCPulse](https://getdmarcpulse.com)), "
        "EU EAA/WCAG ([EAAPulse](https://eaapulse.com)), "
        "PCI DSS 4.0 SRI ([ScriptVouch](https://scriptvouch.com)), "
        "Trust Center ([SignetRoom](https://signetroom.com)), "
        "Breach Exposure ([BreachRate](https://breachrate.com)), "
        "EU CRA SBOM ([VeriSBOM](https://verisbom.com)).\n"
    )


def main_domain_check(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="slaterule-domain-check",
        description="Run a live 6-instrument SlateRule compliance check in pre-commit.",
    )
    parser.add_argument("--domain", default=os.environ.get("SLATERULE_DOMAIN", ""), help="Target domain to check (or set SLATERULE_DOMAIN env var).")
    parser.add_argument("--min-score", type=int, default=0, help="Fail the hook (exit 1) if composite score (0-950) is below this threshold.")
    parser.add_argument("--timeout", type=int, default=15, help="HTTP timeout in seconds (default: 15).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Print raw JSON response.")
    parser.add_argument("--print-badge", action="store_true", help="Also print a copy-paste live Badge Studio Markdown snippet.")
    args = parser.parse_args(argv)

    if not args.domain:
        print("[slaterule] No domain configured. Pass --domain yourdomain.com or set SLATERULE_DOMAIN.", file=sys.stderr)
        return 2

    try:
        domain = normalize_domain(args.domain)
    except ValueError as exc:
        print(f"[slaterule] {exc}", file=sys.stderr)
        return 2

    try:
        data = fetch_suite_check(domain, timeout=args.timeout)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        print(f"[slaterule] Failed to reach SlateRule API for {domain}: {exc}", file=sys.stderr)
        return 1

    composite = int(data.get("composite", 0))
    if args.as_json:
        print(json.dumps(data, indent=2))
    else:
        grade = data.get("grade", "N/A")
        cert_id = data.get("certId", "")
        print(f"SlateRule Compliance Check — {domain}")
        print(f"Composite: {composite}/950 ({grade}) | Cert: {cert_id}")
        instruments = data.get("instruments", {})
        for key, (label, _) in INSTRUMENT_LINKS.items():
            inst = instruments.get(key)
            if isinstance(inst, dict):
                val = inst.get("value", "-")
                sub = inst.get("sub", "")
                st = inst.get("status", "")
                print(f"  - {label}: {val} ({st}) {sub}".rstrip())
        print(f"Full report & PDF evidence: {API_BASE}/?domain={urllib.parse.quote(domain)}&ref=pre-commit")
        if args.print_badge:
            print(f"Live badge Markdown: {badge_markdown(domain)}")

    if args.min_score > 0 and composite < args.min_score:
        print(f"[slaterule] FAIL: {domain} composite score {composite} is below --min-score {args.min_score}.", file=sys.stderr)
        return 1
    return 0


def main_security_badge(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="slaterule-security-badge",
        description="Verify or scaffold a live SlateRule Badge Studio SVG in SECURITY.md / README.md.",
    )
    parser.add_argument("--domain", default=os.environ.get("SLATERULE_DOMAIN", ""), help="Target domain for the live trust badge.")
    parser.add_argument("--contact", default="", help="Security contact email for --scaffold output (default: security@<domain>).")
    parser.add_argument("--scaffold", action="store_true", help="Print a ready-to-paste SECURITY.md live verification block and exit 0.")
    parser.add_argument("files", nargs="*", help="Markdown files to inspect.")
    args = parser.parse_args(argv)

    if not args.domain:
        print("[slaterule-badge] Pass --domain yourdomain.com or set SLATERULE_DOMAIN.", file=sys.stderr)
        return 2

    try:
        domain = normalize_domain(args.domain)
    except ValueError as exc:
        print(f"[slaterule-badge] {exc}", file=sys.stderr)
        return 2

    if args.scaffold:
        print(security_md_block(domain, args.contact))
        return 0

    expected_fragment = f"/badge/{domain}.svg"
    targets = args.files or [p for p in ("SECURITY.md", "README.md") if os.path.isfile(p)]
    if not targets:
        print("[slaterule-badge] No SECURITY.md or README.md found. Run with --scaffold to generate one.")
        return 1

    for path in targets:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
        except OSError:
            continue
        if expected_fragment in content:
            print(f"[slaterule-badge] OK: live SlateRule badge found in {path} ({expected_fragment}).")
            return 0

    print(
        f"[slaterule-badge] Missing live SlateRule badge ({expected_fragment}) in {', '.join(targets)}.\n"
        f"Add this snippet:\n  {badge_markdown(domain)}",
        file=sys.stderr,
    )
    return 1


if __name__ == "__main__":
    raise SystemExit(main_domain_check())
