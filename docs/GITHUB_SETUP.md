# GitHub publishing and distribution

[Project overview](../README.md)

## Recommended starting point

Use the clean folder produced by `python3 scripts/build_public_package.py`, located beneath `output/packages/`. It contains no `.git` history, credentials, raw snapshots, local archive, generated reports, or reference repositories. A ZIP of the same folder is created alongside it.

`PACKAGE_MANIFEST.json` lists every shipped file except the manifest itself, with its SHA-256 digest and byte size. The ZIP is suitable for transfer; GitHub should receive the extracted source files rather than only the ZIP.

## Review before publishing

1. Read the README, case study, results provenance, and limitations.
2. Confirm that any personal role statement is accurate.
3. Run the offline verification and local tests using the setup guide.
4. Inspect the extracted files. Only `.env.example` and `dbt/profiles.yml.example` should be present, never real credentials.
5. Review the included authentic dashboard captures and source links. Live access depends on the report's existing permissions; public access has not been verified. Keep every current result artifact on the same collection date, and distinguish all-currency export totals from USD dashboard totals.
6. Choose a license only if you intend to grant the relevant reuse rights. No license is supplied by default.

## Publish the clean folder

Create a new empty repository on GitHub, such as `etsy-sourcing-intelligence-v2`. From the extracted package folder, replace `YOUR_USERNAME` and verify that the repository name is the new destination:

```bash
git init -b main
git add .
git diff --cached --stat
git status --short
git commit -m "Publish Etsy sourcing intelligence portfolio package"
git remote add origin https://github.com/YOUR_USERNAME/etsy-sourcing-intelligence-v2.git
git remote -v
git push -u origin main
```

These are instructions, not actions already performed. Review the staged files before committing.

## If publishing the original working repository

Review its full history separately. `.gitignore` does not remove files already tracked or erase previous commits. Historical aggregate exports and legacy artifacts were moved to the ignored local archive in this packaging pass; the staged deletion state must be reviewed if publishing the existing repository. Do not assume the current working tree proves old history is safe.

Downloaded reference projects live in `reference-github/`. The package builder uses an allowlist in addition to `.gitignore`.

## Suggested repository metadata

- Name: `etsy-sourcing-intelligence-v2`
- Description: `A Python, BigQuery, and dbt MVP for evidence-aware Etsy market screening and Mexico-to-U.S. sourcing research.`
- Topics: `analytics-engineering`, `dbt`, `bigquery`, `python`, `marketplace-analytics`, `portfolio`

Keep the portfolio website in a separate repository. Use its case-study page to link back to this project once it has a real published URL.
