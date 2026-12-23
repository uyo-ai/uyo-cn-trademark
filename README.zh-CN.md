<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./docs/assets/hiuyo-wordmark-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./docs/assets/hiuyo-wordmark-light.svg" />
  <img src="./docs/assets/hiuyo-wordmark-light.svg" alt="hiuyo logo" height="50" />
</picture>

# uyo-cn-trademark

**由 `uyo` 开源的中国商标自助申请与品牌矩阵保护 Agent Skill（兼容 `skills.sh`、腾讯 WorkBuddy 开放平台、Claude.ai 与 ClawHub）。**

[![Author: uyo](https://img.shields.io/badge/Author-uyo-FF6B4A?style=flat-square)](https://github.com/uyo-ai)
[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-SKILL.md-FFB84D?style=flat-square)](https://skills.sh)
[![CI](https://github.com/uyo-ai/uyo-cn-trademark/actions/workflows/ci.yml/badge.svg)](https://github.com/uyo-ai/uyo-cn-trademark/actions/workflows/ci.yml)
[![GitHub Stars](https://img.shields.io/github/stars/uyo-ai/uyo-cn-trademark?style=flat-square&color=FFB84D)](https://github.com/uyo-ai/uyo-cn-trademark/stargazers)
[![GitHub Forks](https://img.shields.io/github/forks/uyo-ai/uyo-cn-trademark?style=flat-square)](https://github.com/uyo-ai/uyo-cn-trademark/network/members)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-16a34a?style=flat-square)](./CONTRIBUTING.md)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](./LICENSE)

[English](./README.md) · [简体中文](./README.zh-CN.md) · [贡献指南](./CONTRIBUTING.md) · [安全规范](./SECURITY.md)

<br />

<img src="./docs/assets/uyo-hero-banner.png" alt="uyo-cn-trademark 创意封面图" width="100%" />

</div>

---

面向独立开发者、SaaS 创业者与中小企业，覆盖 **国家知识产权局（CNIPA）商标网上服务系统（270 元/类自助电子申报）** 的前期全部准备工作：

- **可注册性预审指南**：依据《商标法》第 10/11/30/31 条快速排除禁用词、弱显著词与高撞车风险词。
- **行业尼斯分类预设 + 10 项标准小项**：内置 `app`、`saas`、`ai`、`ecommerce`、`content`、`hardware` 等 CNIPA 官方标准中文小项（每类恰好 10 项，零超项费）。
- **官费自动核算**：精准计算电子申报官费（270 元/类 + 超项 27 元/项）。
- **近似查重词表生成器**：自动生成中文字拆词、英文形近/元音替换变体查重清单，配合中国商标网人工核验。
- **合标黑白商标图样生成器**：一键生成符合 CNIPA 要求的白底黑字 JPG（400–1500px、sRGB、300 DPI、≤200KB），支持中英文混排与批量出图。
- **全周期商标台账 CLI**：本地 JSON 记录申请号、类别、状态，精准推算受理/实审/公告期满/10 年续展提醒并导出 Markdown 表格。

---

## 安装

### 方式一：通过 Agent Skills CLI 一键安装（推荐）

支持 Antigravity、Claude Code、Cursor、Codex、GitHub Copilot 等兼容 `SKILL.md` 的 AI 工具：

```bash
npx skills add uyo-ai/uyo-cn-trademark
```

或手动克隆到通用 Skills 目录：

```bash
git clone https://github.com/uyo-ai/uyo-cn-trademark.git ~/.agents/skills/uyo-cn-trademark
```

### 方式二：安装 Python 图样生成依赖（可选，仅 `generate_specimen.py` 需要）

```bash
pip install pillow
```

> `plan_filing.py` 与 `track_trademarks.py` 均为纯 Python 标准库实现，零第三方依赖。

---

## 快速上手

### 1. 生成品牌/App 矩阵完整申报方案 + 查重表 + 黑白图样

```bash
python3 scripts/plan_filing.py \
  --brands "KOVAFLOW,青云笔记,星河手账" \
  --preset app \
  --applicant-type company \
  --make-specimens \
  --out ./trademark-pack
```

执行后在 `./trademark-pack/` 下生成：
- `filing-plan.md`：完整申报方案（主体材料清单、官费明细、每类 10 项官方标准小项、近似查重词表、网申操作步骤）
- `items.csv`：可直接对照填报的类别与标准小项明细表
- `specimens/*.jpg`：符合 CNIPA 规格的 1000×1000 300 DPI 白底黑字商标图样

### 2. 单独生成黑白商标图样

```bash
python3 scripts/generate_specimen.py --text "KOVAFLOW" --out ./KOVAFLOW.jpg --size 1000
```

### 3. 记录并追踪已提交的商标

```bash
python3 scripts/track_trademarks.py add \
  --name "KOVAFLOW" --class 9 --app-no "81234567" \
  --filed-date "2026-12-23" --status filed

python3 scripts/track_trademarks.py list
```

---

## 目录结构

```text
uyo-cn-trademark/
├── .github/
│   ├── workflows/ci.yml           # Python 3.10/3.11/3.12 自动测试
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── ISSUE_TEMPLATE/
├── SKILL.md                       # Agent Skill 核心指令（兼容 skills.sh & WorkBuddy）
├── README.md                      # 英文主文档
├── README.zh-CN.md                # 中文完整文档
├── CONTRIBUTING.md                # 贡献规范
├── SECURITY.md                    # 安全与合规说明
├── CODE_OF_CONDUCT.md             # 社区行为准则
├── LICENSE                        # MIT 协议
├── docs/assets/                   # hiuyo 极简双主题字标与创意封面图
├── references/
│   ├── nice-presets.md            # 常用行业尼斯分类与 CNIPA 标准 10 项参考
│   └── preexam-rules.md           # 可注册性预审、近似判断与防坑指南
├── scripts/
│   ├── nice_catalog.py            # 尼斯分类数据、官费计算与近似词变体引擎
│   ├── plan_filing.py             # 申报方案 / CSV / 图样一键打包工具
│   ├── generate_specimen.py       # CNIPA 合标 300 DPI 黑白 JPG 图样生成器
│   └── track_trademarks.py        # 商标申请进度与到期台账 CLI
└── tests/
    └── test_cn_trademark.py       # 单元测试
```

---

## Star 趋势（Star History）

<a href="https://www.star-history.com/#uyo-ai/uyo-cn-trademark&Date">
 <picture>
   <source media="(prefers-color-scheme: dark)" srcset="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date&theme=dark" />
   <source media="(prefers-color-scheme: light)" srcset="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date" />
   <img alt="Star History Chart" src="https://api.star-history.com/svg?repos=uyo-ai/uyo-cn-trademark&type=Date" />
 </picture>
</a>

---

## 免责声明、贡献与协议

- **免责声明**：本项目仅供中国商标自助申报效率辅助与信息整理之用，不构成法律意见或代理承诺。官方实时近似状态、审查结论及法律争议请以国家知识产权局（CNIPA）官方公告与执业商标律师意见为准。
- 欢迎贡献更多行业尼斯分类预设或脚本改进，详见 [CONTRIBUTING.md](./CONTRIBUTING.md)、[SECURITY.md](./SECURITY.md) 与 [CODE_OF_CONDUCT.md](./CODE_OF_CONDUCT.md)。
- 基于 [MIT](./LICENSE) 协议开源 © 2026 uyo (uyo-ai)。
