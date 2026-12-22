# Security report

Replace this with `security-report.md` from the workflow's `security-reports` artifact.

## My analysis

| Finding | Risk | Fix | Verified |
|---|---|---|---|
| Hardcoded API key | | | |
| SQL injection | | | |
| Reflected XSS | | | |
| PyYAML CVE-2020-14343 | | | |
## Accepted false positive
ZAP rule 43, Source Code Disclosure - File Inclusion, on `/search?q=`.
ZAP sent the page name "search", which the page echoed back. The evidence field was empty and the code reads no files from user input. The exception covers only this URL, parameter and attack value. Reviewed December 2026.
