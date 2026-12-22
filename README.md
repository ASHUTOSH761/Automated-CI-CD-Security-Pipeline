# Automated CI/CD Security Pipeline

A GitHub Actions pipeline that scans an application and blocks deployment when the security policy is broken.

**Build -> Scan -> Report -> Gate -> Deploy**

> The sample app is deliberately vulnerable. Do not expose it to the internet. The API key in it is fake.

| Stage | Tool | Blocks on |
|---|---|---|
| Secrets | Gitleaks | any finding |
| SAST | Semgrep | ERROR or higher |
| Dependencies and image | Trivy | CRITICAL with an available fix |
| DAST | OWASP ZAP | High risk |

A missing or unreadable report also blocks deployment.

## Run it
Push to `main`, or use **Actions > Security Pipeline > Run workflow**. The first run should fail. Download the `security-reports` artifact for the results.

## Run the app locally
    docker build -t sample-app .
    docker run --rm -p 127.0.0.1:5000:5000 sample-app

## Fixing the findings
1. **Secret:** read it with `os.environ.get("API_KEY")`.
2. **SQL injection:** `execute("SELECT name FROM users WHERE id = ?", (user_id,))`
3. **XSS:** wrap the input with `markupsafe.escape(q)`.
4. **Dependency:** upgrade PyYAML to a current release.

Gitleaks scans Git history, so the old key is still found after step 1. For a real key, revoke it first. For this fake one, add the finding's fingerprint to `.gitleaksignore` and note why.

## Supply chain note
Actions are pinned to commit SHAs, because tags can be moved (as happened to `trivy-action` in March 2026). Scanner images are pinned by version tag; pinning by digest would be stricter.

## Screenshots
Add the failed run, the passing run and the report summary to `screenshots/`.
