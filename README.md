<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/hiuyo-wordmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./docs/assets/hiuyo-wordmark-light.svg" />
  <img src="./docs/assets/hiuyo-wordmark-light.svg" alt="hiuyo logo" height="50" />
</picture>

# uyo-cn-trademark

**End-to-end China Trademark (CNIPA) self-filing & brand portfolio protection Agent Skill by `uyo` — compatible with `skills.sh`, WorkBuddy Open Platform, Claude.ai, and ClawHub.**

[![Author: uyo](https://img.shields.io/badge/Author-uyo-FF6B4A?style=flat-square)](https://github.com/uyo-ai)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-FFB84D?style=flat-square)](https://skills.sh)
[![CI](https://github.com/uyo-ai/uyo-cn-trademark/actions/workflows/ci.yml/badge.svg)](https://github.com/uyo-ai/uyo-cn-trademark/actions/workflows/ci.yml)
[![GitHub Stars](https://img.shields.io/github/stars/uyo-ai/uyo-cn-trademark?style=flat-square&color=FFB84D)](https://github.com/uyo-ai/uyo-cn-trademark/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/uyo-ai/uyo-cn-trademark?style=flat-square)](https://github.com/uyo-ai/uyo-cn-trademark/network/members)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-16a34a?style=flat-square)](./CONTRIBUTING.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](./LICENSE)

[English](./README.md) · [简体中文](./README.zh-CN.md) · [Contributing](./CONTRIBUTING.md) · [Security](./SECURITY.md)

<br />

<img src="./docs/assets/uyo-hero-banner.png" alt="uyo-cn-trademark Hero Banner" width="100%" />

</div>

---

## Features

Built for indie developers, SaaS founders, and SMBs filing directly on the **CNIPA Online Trademark Service System** (`https://sbj.cnipa.gov.cn`, **¥270 / class** electronic fee):

- **Registrability Pre-Screening**: Heuristic checks against China Trademark Law Articles 10, 11, 30, and 31 (forbidden terms, generic/descriptive roots, single-character risks, mixed-script split warnings).
- **Nice Classification 10-Item Presets**: Curated CNIPA standard Chinese goods/services items for `app`, `saas`, `ai`, `ecommerce`, `content`, and `hardware` (exactly 10 items per class, zero extra-item fees).
- **Official Fee Calculator**: Accurate electronic filing budget (`¥270 / class` + `¥27 / extra item`).
- **Similarity Search Query Generator**: Generates CJK sliding-window substrings and Latin vowel/confusable-letter variants for manual verification on `wcjs.sbj.cnipa.gov.cn`.
- **CNIPA-Compliant B&W Specimen Generator**: Renders crisp black-on-white `1000×1000` **300 DPI sRGB JPG** specimens automatically kept `<= 200 KB`.
- **Lifecycle Portfolio Tracker CLI**: Zero-dependency local JSON ledger tracking application numbers, status, exact 3-month publication deadlines, and 10-year renewal reminders.

---

## Installation

### 1. Install via Agent Skills CLI (Recommended)

Works with Antigravity, Claude Code, Cursor, Codex, GitHub Copilot, Cindy, etc.:

```bash
npx skills add uyo-ai/uyo-cn-trademark
```

### 2. Optional Specimen Dependency

`plan_filing.py` and `track_trademarks.py` use **Python standard library only**. Install Pillow only if generating JPG specimens:

```bash
pip install pillow
```

---

## Quick Start

```bash
# 1. Generate a full filing plan, CNIPA 10-item CSV, similarity queries, and 300 DPI B&W JPGs
python3 scripts/plan_filing.py \
  --brands "KOVAFLOW,青云笔记,星河手账" \
  --preset app \
  --applicant-type company \
  --make-specimens \
  --out ./trademark-pack

# 2. Generate a single CNIPA-compliant B&W JPG specimen
python3 scripts/generate_specimen.py --text "KOVAFLOW" --out ./KOVAFLOW.jpg --size 1000

# 3. Track filed trademarks and renewal milestones
python3 scripts/track_trademarks.py add \
  --name "KOVAFLOW" --class 9 --app-no "81234567" \
  --filed-date "2026-12-23" --status filed
python3 scripts/track_trademarks.py list
```

---

## Repository Structure

```text
uyo-cn-trademark/
├── .github/
│   ├── workflows/ci.yml           # Python 3.10/3.11/3.12 automated pytest suite
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── ISSUE_TEMPLATE/
├── SKILL.md                       # 6-step CNIPA self-filing workflow (multi-platform frontmatter)
├── README.md                      # English documentation
├── README.zh-CN.md                # Chinese documentation
├── CONTRIBUTING.md
├── SECURITY.md
├── CODE_OF_CONDUCT.md
├── LICENSE
├── docs/assets/                   # Adaptive hiuyo wordmarks & hero banner
├── references/
│   ├── nice-presets.md            # CNIPA Nice Classification 10-item presets
│   └── preexam-rules.md           # Pre-screening rules & App Store trademark guide
├── scripts/
│   ├── nice_catalog.py            # Presets, fee calculator, pre-screening & similarity engine
│   ├── plan_filing.py             # Plan Markdown + CSV + specimen pack generator
│   ├── generate_specimen.py       # 300 DPI sRGB B&W JPG specimen generator
│   └── track_trademarks.py        # Local JSON portfolio & renewal tracker CLI
└── tests/
    └── test_cn_trademark.py       # Pytest unit tests
```

---

## Star History

<a href="https://www.star-history.com/#uyo-ai/uyo-cn-trademark&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date" />
 </picture>
</a>

---

## Disclaimer, Contributing & License

- **Disclaimer**: This skill assists with workflow preparation and record-keeping only and does not constitute formal legal advice. Never bypass official CNIPA CAPTCHA or anti-bot protections.
- See [CONTRIBUTING.md](./CONTRIBUTING.md), [SECURITY.md](./SECURITY.md), and [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md).
- Licensed under [MIT](./LICENSE) © 2026 uyo (uyo-ai).
