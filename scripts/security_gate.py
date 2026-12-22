#!/usr/bin/env python3
"""Read all scanner reports, write a summary, and fail if the policy is broken."""
import json
import os
import sys
from pathlib import Path

out = Path(sys.argv[1] if len(sys.argv) > 1 else "out")


def gitleaks(data):
    for f in data:
        yield True, "Secret", f["RuleID"], f'{f["File"]}:{f["StartLine"]}'


def semgrep(data):
    for f in data["results"]:
        sev = f["extra"]["severity"]
        yield sev in ("ERROR", "HIGH", "CRITICAL"), sev, f["check_id"], f'{f["path"]}:{f["start"]["line"]}'


def trivy(data):
    for result in data.get("Results", []):
        for v in result.get("Vulnerabilities", []):
            yield v["Severity"] == "CRITICAL", v["Severity"], v["VulnerabilityID"], v["PkgName"]


# Reviewed false positive: ZAP rule 43 on /search?q=. It sends the page name
# "search" as input; the page echoes it, so the response differs from a random
# value. No file is read or included (ZAP evidence is empty).
def accepted(alert, instance):
    return (
        alert["pluginid"] == "43"
        and instance["uri"].startswith("http://localhost:5000/search?")
        and instance["param"] == "q"
        and instance["attack"] == "search"
    )


def zap(data):
    for site in data["site"]:
        for a in site["alerts"]:
            blocking = a["riskcode"] == "3" and not all(accepted(a, i) for i in a["instances"])
            yield blocking, a["riskdesc"], a["alert"], site["@name"]


SCANNERS = {
    "Gitleaks": ("gitleaks.json", gitleaks, "any secret"),
    "Semgrep": ("semgrep.json", semgrep, "ERROR or higher"),
    "Trivy": ("trivy.json", trivy, "CRITICAL with a fix"),
    "ZAP": ("zap/zap.json", zap, "High risk"),
}

summary = ["# Security report", "", "| Tool | Blocks on | Findings | Blocking |", "|---|---|---|---|"]
details = []
failed = False

for name, (filename, parse, policy) in SCANNERS.items():
    try:
        findings = list(parse(json.loads((out / filename).read_text())))
    except (OSError, ValueError, KeyError, TypeError) as error:
        # Fail closed: a scan that did not run must not count as a clean scan
        summary.append(f"| {name} | {policy} | SCAN FAILED ({type(error).__name__}) | yes |")
        failed = True
        continue
    blocking = [f for f in findings if f[0]]
    failed = failed or bool(blocking)
    summary.append(f"| {name} | {policy} | {len(findings)} | {len(blocking)} |")
    details += [f"- **{name}** [{sev}] {title} ({where})" for _, sev, title, where in blocking]

report = "\n".join(summary + ["", "## Blocking findings", ""] + (details or ["None listed."]))
report += f"\n\n**Result: {'FAILED - deployment blocked' if failed else 'PASSED'}**\n"
(out / "security-report.md").write_text(report)
print(report)

if os.getenv("GITHUB_STEP_SUMMARY"):
    with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as f:
        f.write(report)

sys.exit(1 if failed else 0)
