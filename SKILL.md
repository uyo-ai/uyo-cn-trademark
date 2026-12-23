---
name: uyo-cn-trademark
version: 1.0.0
display_name: 中国商标自助申请与品牌布局助手（uyo）
display_name_en: China Trademark Self-Filing Assistant (uyo)
description: >-
  中国商标自助申请与品牌布局全流程助手（国家知识产权局 CNIPA 网上服务系统）。
  用于商标可注册性预审（禁用条款/显著性/近似风险）、尼斯分类与标准 10 项小项规划、
  官费计算（270元/类）、合标黑白商标图样 JPG 生成、近似查重检索词生成、申请台账与节点追踪。
  触发词：商标注册、中国商标、CNIPA、商标申请、商标图样、尼斯分类、第9类、第42类、商标查重、品牌保护。
description_zh: 面向独立开发者、创业团队与中小企业的中国大陆商标自助申报全流程助手，覆盖可注册性预审、尼斯分类 10 项标准小项规划、270元/类官费核算、合标黑白 JPG 图样生成、近似检索词生成与全周期台账追踪。
description_en: End-to-end self-filing assistant for China trademarks on CNIPA, covering registrability pre-screening, Nice Classification 10-item presets, official fee calculation (270 CNY/class), compliant B&W JPG specimen generation, similarity query lists, and portfolio tracking.
author: uyo
license: MIT
examples_zh:
  - "帮我规划一个独立 App 品牌 KOVAFLOW 的中国商标注册方案（第9类+第42类），计算官费并生成黑白图样"
  - "先对候选商标「青云笔记」「极速清理」做可注册性预审，并生成去中国商标网查重的检索词表"
  - "把我刚提交的第9类商标录入台账，后续帮我追踪受理、初审公告和10年续展节点"
examples_en:
  - "Plan a China trademark filing for our app brand KOVAFLOW in Classes 9 and 42, calculate CNIPA fees, and generate B&W JPG specimens"
  - "Pre-screen candidate trademark names for registrability and generate CNIPA similarity search query lists"
  - "Record our newly filed Class 9 trademark in the portfolio tracker and estimate acceptance, publication, and renewal milestones"
metadata:
  author: uyo
---

# 中国商标自助申请助手（CNIPA）

面向独立开发者、创业团队与中小企业的**中国大陆商标自助申报全流程工具**（对接国家知识产权局商标网上服务系统 `https://sbj.cnipa.gov.cn`）。

> **合规边界与免责声明**：本技能提供中国商标自助申报流程指引、标准分类规划、合标图样生成与台账管理，**不替代执业商标代理师或律师的正式法律意见**；切勿绕过中国商标网验证码或尝试自动化抓取受保护的官方检索页面，所有官方检索与网上提交均由申请人本人完成。

---

## 一、标准工作流（6 步闭环）

遇到用户要申请中国商标时，按以下顺序推进（以下脚本路径均相对于本 Skill 根目录）：

### 第 1 步：主体资格与经营范围核验
先确认申请人主体类型：
- **企业法人（公司）**：营业执照副本扫描件（JPG/PDF），不限经营范围，可申全类别。
- **个体工商户**：营业执照 + 经营者身份证正反面；**申报类别须与执照经营范围一致或密切相关**（如申第 9 / 42 类软件与技术服务，经营范围应含“软件开发 / 信息技术 / 电子产品 / 科技服务”等字样）。
- **纯自然人（无执照）**：中国大陆纯个人身份证**无法**直接申请商标，需先注册个体户或公司。

### 第 2 步：可注册性预审（先拦掉注定被驳回的词）
对照 `@references/preexam-rules.md` 做三层初筛：
1. **绝对理由（《商标法》第 10 条）**：排除国名、县级以上行政区划地名、夸大宣传/欺骗性词汇、不良影响词汇。
2. **显著性（《商标法》第 11 条）**：排除通用名称（如“记账本”“天气预报”）、直接描述功能/特点的词（如“极速清理”“免费翻译”）。
3. **拆分原则与图样策略**：
   - **中、英、图形分开注册**（组合申报任一要素近似即整件驳回，且拿证后不能拆分使用）。
   - **优先黑白纯文字申报**（不指定颜色，获准注册后实际使用可自由配色）。

### 第 3 步：尼斯分类与 10 项小项规划 + 官费核算
查阅 `@references/nice-presets.md` 或直接调用规划脚本，遵循：
- **官费标准**：电子自助申请 **270 元 / 类 / 件**（含本类 10 个标准商品/服务项目）；每超出 1 项加收 **27 元**。
- **App / 独立开发者黄金组合**：
  - 核心必保：**第 9 类（0901 群组，手机 App / 可下载计算机软件）** + **第 42 类（4220 群组，软件开发 / SaaS / 云计算）**（两类官费共 540 元）。
  - 进阶防御：**第 35 类**（广告/商业推广/市场营销）、**第 38 类**（信息传送/电信通信）、**第 41 类**（教育/在线电子出版）。
- 运行脚本生成完整申报规划、官费明细与查重清单：
  ```bash
  python3 scripts/plan_filing.py \
    --brand "KOVAFLOW" \
    --preset app \
    --applicant-type company \
    --out ./trademark-plan
  ```
  支持的行业预设 `--preset`：`app`、`saas`、`ai`、`ecommerce`、`content`、`hardware`（也可通过 `--classes 9,42,35` 自定义类别）。

### 第 4 步：官方近似检索（提交前必做，驳回不退 270 元）
用 `plan_filing.py` 生成的**近似查重词表**（含完全匹配、拆字组合、英文形近/元音替换变体），让用户前往以下任一渠道人工核验：
- 官方免费查询：`https://wcjs.sbj.cnipa.gov.cn`（中国商标网 → 商标近似查询，按类 + 类似群查询，重点看目标类别核心群组）
- 商业辅助检索：阿里云商标检索、权大师、企查查/天眼查商标检索（注意：官方存在约 1~3 个月的“查询盲期”）

### 第 5 步：生成符合 CNIPA 规范的黑白商标图样
CNIPA 网上服务系统对商标图样的技术要求：
- 格式：**JPG**（sRGB，不可 CMYK，300 DPI）
- 尺寸：**400×400 像素 ~ 1500×1500 像素**（建议 `1000×1000` 正方形）
- 大小：**≤ 200 KB**，白底黑字、边缘清晰无锯齿、四周留白适中

使用内置脚本一键批量生成：
```bash
python3 scripts/generate_specimen.py \
  --text "KOVAFLOW" \
  --out ./trademark-plan/specimens/KOVAFLOW.jpg \
  --size 1000
```
批量生成多个品牌/矩阵名称：
```bash
python3 scripts/generate_specimen.py \
  --batch "KOVAFLOW,青云笔记,星河手账" \
  --out-dir ./trademark-plan/specimens
```

### 第 6 步：网申提交流程与全周期台账追踪
1. 登录 `https://sbj.cnipa.gov.cn` → 网上服务系统 → 注册用户并完成营业执照认证 → 申请软证书（或扫码登录）。
2. 进入「商标注册申请」→ 按规划表逐类填报、上传营业执照与黑白 JPG 图样、勾选 10 个标准小项 → 线上缴纳 270 元/类官费。
3. 拿到申请号后，用台账工具记录并追踪全周期关键节点（受理 ~1 个月、实质审查 ~4–6 个月、初审公告 3 个月、拿证 ~8–10 个月、10 年续展）：
   ```bash
   python3 scripts/track_trademarks.py add \
     --name "KOVAFLOW" --class 9 --app-no "81234567" --filed-date "2026-12-23" --status filed
   python3 scripts/track_trademarks.py list
   ```

---

## 二、工具命令速查

| 脚本 | 作用 | 示例 |
|---|---|---|
| `scripts/plan_filing.py` | 生成多品牌/多类别申报方案、官费预算、CNIPA 标准 10 项清单与近似检索词表（支持 `--make-specimens` 一键出图） | `python3 scripts/plan_filing.py --brand "KOVAFLOW" --preset app --make-specimens --out ./out` |
| `scripts/generate_specimen.py` | 生成符合 CNIPA 要求的 300 DPI 黑白标准字体 JPG 图样（自动校验分辨率与文件大小） | `python3 scripts/generate_specimen.py --text "KOVAFLOW" --out ./KOVAFLOW.jpg` |
| `scripts/track_trademarks.py` | 管理个人/团队商标台账、精准推算审查/公告与 10 年续展日期并导出 Markdown 表格 | `python3 scripts/track_trademarks.py list --format md` |

---

## 三、延伸参考文档

- `@references/nice-presets.md`：中国商标局标准商品/服务项目清单（App/SaaS/AI/电商/内容/硬件）
- `@references/preexam-rules.md`：绝对理由、显著性、近似判断、App 矩阵命名与 App Store 维权/避坑指南
