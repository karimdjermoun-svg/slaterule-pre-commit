# slaterule-pre-commit

[![SlateRule Compliance Score](https://slaterule.com/badge/slaterule.com.svg?size=pill&theme=auto)](https://slaterule.com/?domain=slaterule.com&ref=pre-commit-readme)

Zero-dependency [`pre-commit`](https://pre-commit.com) hooks for **live 6-instrument domain compliance checks** and **live SVG trust badge verification** in `SECURITY.md` and `README.md`.

Powered by the keyless [SlateRule](https://slaterule.com/?ref=pre-commit) compliance suite:
- **Email Auth (DMARC / SPF / DKIM):** [DMARCPulse](https://getdmarcpulse.com/?ref=pre-commit)
- **EU EAA / WCAG Accessibility:** [EAAPulse](https://eaapulse.com/?ref=pre-commit)
- **PCI DSS 4.0 Script Integrity (SRI / CSP):** [ScriptVouch](https://scriptvouch.com/?ref=pre-commit)
- **Enterprise Trust Center Readiness:** [SignetRoom](https://signetroom.com/?ref=pre-commit)
- **Breach Exposure & Security Posture:** [BreachRate](https://breachrate.com/?ref=pre-commit)
- **EU CRA SBOM Readiness:** [VeriSBOM](https://verisbom.com/?ref=pre-commit)

## Why use this in `pre-commit`?

- **Pure Python 3 stdlib** — zero third-party packages, zero API keys, installs in <1 second inside `pre-commit`.
- **Catch regressions before release** — enforce a minimum 0–950 composite compliance score (`--min-score 750`) before tagging or pushing.
- **Keep `SECURITY.md` & `README.md` verifiable** — ensure your repository embeds a live, auto-updating [SlateRule Badge Studio](https://slaterule.com/?ref=pre-commit-badge) SVG (`/badge/<domain>.svg`) instead of stale static screenshots.

## Quickstart

Add to your repository's `.pre-commit-config.yaml`:

```yaml
repos:
  - repo: https://github.com/karimdjermoun-svg/slaterule-pre-commit
    rev: v1.0.0
    hooks:
      - id: slaterule-domain-check
        args: ["--domain", "yourdomain.com", "--min-score", "750", "--print-badge"]
      - id: slaterule-security-badge
        args: ["--domain", "yourdomain.com"]
```

Run immediately:

```bash
pre-commit run slaterule-domain-check --all-files
```

## Generate a `SECURITY.md` Live Verification Block

```bash
slaterule-security-badge --domain yourdomain.com --contact security@yourdomain.com --scaffold
```

Outputs an RFC 9116-aligned Markdown section with your live auto-updating SVG trust badge:

```markdown
[![SlateRule Compliance Score](https://slaterule.com/badge/yourdomain.com.svg?size=pill&theme=auto)](https://slaterule.com/?domain=yourdomain.com&ref=pre-commit)
```

## Hook Reference

### `slaterule-domain-check`
- `--domain <domain>` (or `SLATERULE_DOMAIN` env var): Target domain to audit.
- `--min-score <int>`: Fail with exit code `1` if the composite score (0–950) is below this threshold.
- `--print-badge`: Print the copy-paste Markdown snippet for your live SVG trust badge.
- `--json`: Print the raw JSON payload from `https://slaterule.com/api/suite-check`.
- `--timeout <seconds>`: HTTP timeout (default: `15`).

### `slaterule-security-badge`
- `--domain <domain>` (or `SLATERULE_DOMAIN` env var): Expected domain in `/badge/<domain>.svg`.
- `--scaffold`: Print a ready-to-paste `SECURITY.md` section with live trust badge and exit `0`.
- `--contact <email>`: Security contact email used by `--scaffold`.

## Continuous Monitoring, Alerts & Audit-Ready PDF Evidence

Need automated weekly drift alerts, multi-domain dashboards, and timestamped PDF evidence packets for enterprise security questionnaires?
Run a full audit or upgrade at **[slaterule.com](https://slaterule.com/?ref=pre-commit-upgrade)**.

## License

MIT — see [LICENSE](LICENSE).
