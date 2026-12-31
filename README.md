# LeoCor 2026 — Engineering Archive

**Build with purpose. Validate with evidence.**

A personal engineering archive by Leoncio U. Coronado Jr. for the DEV New Year Challenge: Build Your 2026 Archive. This independent Python/Streamlit application tells the story of three engineering projects through curated evidence, interactive milestones and an optional Gemini-powered evidence explorer. It does not merge or operate the original systems.

**[Explore the live archive](https://leocor-2026-archive.streamlit.app/) · [Public GitHub repository](https://github.com/FirstNoell/leocor-2026-engineering-archive)**

## Three projects, one engineering philosophy

| Project | Documented accomplishment | Engineering lesson |
| --- | --- | --- |
| Google Business Lead Research | 121 regression tests passed in 35.44 seconds, as recorded in its README | Separate AI assessment from deterministic validation. |
| LeadFlow | 114 input records reconciled in a documented 41-second Azure job: 109 approved, 1 review, 4 excluded | Missing AI results must not be treated as approvals. |
| Website Technology Detector | 24 declared output schema fields, deterministic detection and optional intelligence workflows | Technology signals are evidence, not proof of business intent. |

The archive contains three project profiles, 15 documented evidence records, two pending records and four milestones. Historical claims are based on supplied project documentation, not independently repeated tests of the original systems. Pending records are labeled rather than promoted to verified results. No raw client datasets or original private implementation code are intended for publication.

## Explore the archive

- **Overview:** engineering identity, project cards, evidence coverage and lessons.
- **Projects:** project-specific evidence and a comparison of two distinct LeadFlow runs.
- **Timeline:** dated milestones separated from year-only records.
- **Evidence:** searchable and filterable curated claims with sources and status.
- **Ask LeoCor AI:** Gemini selects documented evidence IDs; local keyword retrieval is available without an API key.
- **2027 roadmap:** proposed goals for reliable automation and international client work.

## Run locally (Python 3.11)

Windows CMD / PyCharm:

```bat
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.venv\Scripts\python.exe -m scripts.validate_archive
.venv\Scripts\python.exe -m pytest tests -q
.venv\Scripts\python.exe -m streamlit run app.py
```

In PyCharm, select `.venv\Scripts\python.exe` as the project interpreter. On Linux/macOS use `.venv/bin/python` after creating the virtual environment. Keyword-search mode does not require a paid service or an API key.

## Optional Gemini configuration

1. Verify model availability, quotas and free-tier access in a dedicated Google AI Studio project without paid billing.
2. Copy `.streamlit/secrets.example.toml` to `.streamlit/secrets.toml`. Set the API key, supported model ID (locally tested: `gemini-3.5-flash-lite`) and `GEMINI_ENABLED = true`. Keep the actual key private.
3. Restart Streamlit and use **Ask LeoCor AI**. Check the result mode and evidence IDs. A fallback is not proof of a successful Gemini response.
4. The in-process budget of 20 requests per UTC day and session cooldown reduce usage but are not durable across server restarts. Provider quotas and billing settings remain the real cost controls. No automatic application-level retry or paid fallback is intended.

Do not enter personal, client or confidential information. With Gemini enabled, the question and public-safe curated claims are sent to Google.

## Architecture

`data/archive.json` → Pydantic validation → Streamlit views and Plotly charts.

For an AI query, Gemini optionally selects and orders documented evidence IDs using a structured response. Python checks the response schema and rejects unknown, duplicate, pending or otherwise invalid references; the UI renders stored claims and sources, not generated factual prose. Local retrieval remains available if Gemini is unavailable. Reference validity alone does not prove semantic relevance or the truth of the underlying documentation.

## Recorded validation — December 31, 2026

- Local Windows archive validation: 3 projects, 15 documented records, 2 pending records, 4 milestones.
- Local Windows regression suite: **32 passed in 1.00 seconds**.
- Earlier live Gemini acceptance: 3/3 scenarios (documented metric, deployment scope and abstention when evidence was missing). These live calls preceded the presentation update, which was designed to preserve the AI module.
- Desktop navigation and browser filters validated: LeadFlow timeline returned two milestones; Pending evidence returned LF-001 and WTD-001.
- Basic mobile layout and sidebar navigation inspected in Chrome iPhone 12 Pro emulation (390 × 844); not physical-device or comprehensive mobile testing.
- Public GitHub publication completed; copyright notice published. Common credential-pattern scan of the initial committed archive returned no matches; sensitive local paths were excluded. This is not a comprehensive security audit.
- Streamlit Community Cloud deployment completed; the author confirmed anonymous access in a browser without login.
- One live cloud Gemini scenario passed: the regression-test question selected GBLR-001 in `gemini` mode (121 tests, 35.44 seconds). The three earlier local scenarios and this cloud scenario are limited acceptance checks, not a general AI accuracy benchmark.

See [acceptance gates](docs/acceptance.md) and [evidence collection](docs/evidence_collection.md) for the recorded acceptance scope and remaining limitations. These results concern the archive unless explicitly attributed to a historical project.

## Publication and deployment

The archive is deployed on Streamlit Community Cloud with `app.py` and `requirements.txt`, using the free hosting configuration and deployment-only Gemini secrets. No additional development or hosting expenses were reported at acceptance. Availability and free-tier quotas remain subject to provider limits; the application-level request budget is not a durable billing control.

- Live application: https://leocor-2026-archive.streamlit.app/
- Source repository: https://github.com/FirstNoell/leocor-2026-engineering-archive
- Competition article: submission pending at this checkpoint; no unpublished article URL is asserted.

The author approved public release of this separate archive, its curated evidence and personal goals. Proprietary operational systems are not included. No open-source license was granted; see the copyright notice below.

## AI assistance

ChatGPT assisted with architecture, implementation, documentation and testing guidance. The author supplied project documentation and executed local validation. Gemini provides optional runtime evidence selection. Project claims and limitations are curated rather than generated as factual prose.

Official references: https://ai.google.dev/gemini-api/docs ; https://docs.streamlit.io/deploy/streamlit-community-cloud ; https://dev.to/challenges/new-year-2026-12-30

## Copyright and permitted use

Copyright © 2026 Leoncio U. Coronado Jr. — LeoCor. All rights reserved, to the extent of rights held by the copyright owner.

Public visibility is not an open-source license. See [COPYRIGHT.md](COPYRIGHT.md) for permitted use, applicable exceptions and third-party rights.
