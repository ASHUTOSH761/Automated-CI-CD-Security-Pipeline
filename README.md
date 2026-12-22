# Automated CI/CD Security Pipeline

A DevSecOps project by **Ashutosh Kumar Ray**. A GitHub Actions pipeline scans an application and blocks deployment when the security policy is broken.

**Build → Scan → Report → Gate → Deploy**

> ⚠️ The sample app is deliberately vulnerable. Do not expose it to the internet. The API key in it is fake.

## The project
## Results
The first run was blocked with 8 blocking findings. After fixing the code and dependency and reviewing one ZAP false positive, the pipeline passed. The planted vulnerabilities described below are fixed on `main`; see the commit history for the vulnerable version.

| Stage | Tool | Blocks on |
|---|---|---|
| Secret detection | Gitleaks | Any finding |
| Static analysis (SAST) | Semgrep | ERROR or higher |
| Dependencies and image | Trivy | CRITICAL with an available fix |
| Dynamic testing (DAST) | OWASP ZAP | High risk |

A missing or unreadable report also blocks deployment. The deploy step is simulated.

### Planted vulnerabilities
- Hardcoded API key
- SQL injection
- Reflected cross-site scripting
- Old PyYAML version (CVE-2020-14343)

### Run it
Push to `main`, or use **Actions → Security Pipeline → Run workflow**. With the vulnerabilities in place, the run should fail. Download the `security-reports` artifact to read the findings.

Run the app locally:

```bash
docker build -t sample-app .
docker run --rm -p 127.0.0.1:5000:5000 sample-app
```

### Fixing the findings
1. Read the key from an environment variable. Gitleaks also scans history, so record the fake key's fingerprint in `.gitleaksignore`.
2. Use a parameterised SQL query.
3. Escape user input with `markupsafe.escape`.
4. Upgrade PyYAML.

### Supply chain note
GitHub Actions are pinned to commit SHAs. Scanner images are pinned by version tag.

## The course
I completed the **TryHackMe DevSecOps learning path** on 21 December 2026 (26 hours 45 minutes). The path covers CI/CD pipeline security, Infrastructure as Code security, containerisation security and DevSecOps frameworks. This project lets me practise the pipeline and container topics.

![TryHackMe DevSecOps certificate of Ashutosh Kumar Ray](certificates/TryHackMe-DevSecOps.png)
