#!/usr/bin/env python3
"""中国商标自助申请全套规划生成器。

一次性产出：
  1. filing-plan.md：主体材料核对、官费预算、尼斯分类 10 项标准清单、每个候选词的可注册性预审与近似检索词表、网申步骤
  2. items.csv：可直接对照中国商标网填报的类别与标准商品/服务项目表
  3. specimens/*.jpg（加 --make-specimens 时自动调用 generate_specimen.py 生成黑白图样）

用法：
  python3 plan_filing.py --brands "KOVAFLOW,青云笔记,星河手账" --preset app --applicant-type company --make-specimens --out ./trademark-pack
"""

from __future__ import annotations

import argparse
import csv
import sys
from datetime import date
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import nice_catalog as nc  # noqa: E402

APPLICANT_DOCS = {
    "company": [
        "加盖公章的企业《营业执照》副本彩色扫描件（JPG/PDF，清晰可读）",
        "黑白商标图样 JPG（400×400 ~ 1500×1500 像素，≤ 200KB）",
        "中国商标网（https://sbj.cnipa.gov.cn）已认证账号及数字软证书 / 扫码登录工具",
    ],
    "sole": [
        "《个体工商户营业执照》副本彩色扫描件（JPG/PDF，经营范围需含相关业务字样）",
        "经营者本人身份证正反面清晰扫描件（JPG）",
        "黑白商标图样 JPG（400×400 ~ 1500×1500 像素，≤ 200KB）",
        "中国商标网（https://sbj.cnipa.gov.cn）已认证个体户账号",
    ],
}

RISK_LABELS = {
    "low": "低风险（建议查重后优先申报）",
    "medium": "中风险（存在撞车或拆分注意项，务必先查重）",
    "high": "高风险（强烈建议改名或拆分后再报）",
}


def resolve_classes(preset: str, custom_classes: str, include_defense: bool) -> list[int]:
    if custom_classes.strip():
        out: list[int] = []
        for raw in custom_classes.split(","):
            raw = raw.strip()
            if not raw:
                continue
            cls = int(raw)
            if cls not in nc.NICE_CLASSES:
                supported = ", ".join(str(k) for k in sorted(nc.NICE_CLASSES))
                raise ValueError(f"暂未内置第 {cls} 类标准预设（当前内置：{supported}）")
            if cls not in out:
                out.append(cls)
        return out
    p = nc.INDUSTRY_PRESETS[preset]
    classes = list(p["core_classes"])
    if include_defense:
        for c in p["defense_classes"]:
            if c not in classes:
                classes.append(c)
    return classes


def build_plan(
    brands: list[str],
    preset: str,
    classes: list[int],
    applicant_type: str,
    out_dir: Path,
    make_specimens: bool = False,
    upper_latin: bool = False,
) -> dict:
    out_dir.mkdir(parents=True, exist_ok=True)
    preset_info = nc.INDUSTRY_PRESETS[preset]
    fee = nc.calculate_fee(len(brands), classes, items_per_class=10)
    preexams = [nc.preexam_mark(b, classes=classes) for b in brands]

    # 可选生成黑白商标图样
    specimen_paths: dict[str, str] = {}
    if make_specimens:
        import generate_specimen as gs

        spec_dir = out_dir / "specimens"
        for b in brands:
            target = spec_dir / f"{gs._safe_filename(b)}.jpg"
            info = gs.render_specimen(b, target, size=1000, uppercase_latin=upper_latin)
            specimen_paths[b] = info["path"]

    # 写 items.csv（方便直接对照网申勾选）
    csv_path = out_dir / "items.csv"
    with csv_path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.writer(fh)
        writer.writerow(["商标名称", "尼斯类别", "类似群", "标准商品/服务项目（CNIPA）"])
        for b in brands:
            for cls in classes:
                for grp, item_name in nc.NICE_CLASSES[cls]["items"]:
                    writer.writerow([b, f"第{cls}类", grp, item_name])

    classes_desc = ", ".join(f"第 {c} 类（{nc.NICE_CLASSES[c]['name']}）" for c in classes)
    # 组装 Markdown 申报方案
    lines: list[str] = [
        f"# 中国商标自助申请规划方案（{date.today().isoformat()}）",
        "",
        f"- **行业预设**：{preset_info['label']}（`{preset}`）",
        f"- **申请主体**：{'企业法人（公司）' if applicant_type == 'company' else '个体工商户'}",
        f"- **候选商标（{len(brands)} 件）**：{', '.join(f'`{b}`' for b in brands)}",
        f"- **申报类别（{len(classes)} 类）**：{classes_desc}",
        f"- **官费合计**：**¥{fee['total_cny']}**（共 {fee['total_filings']} 件申请 × ¥{fee['per_filing_cny']}/件，每类含 10 项标准项目，0 超项费）",
        "",
        "> 提示：官费提交后若被实质审查驳回不予退还，请务必先按第 2 节的近似检索词表在中国商标网完成免费查重。",
        "",
        "---",
        "",
        "## 一、主体资格与准备材料",
        "",
    ]
    for doc in APPLICANT_DOCS[applicant_type]:
        lines.append(f"- [ ] {doc}")
    if applicant_type == "sole":
        lines.append(f"- [ ] **个体户经营范围核对**：建议确认营业执照包含类似字样：`{preset_info['scope_hint']}`")

    lines += [
        "",
        "---",
        "",
        "## 二、候选商标可注册性预审 & 近似检索词表",
        "",
        "请前往中国商标网免费查询入口 `https://wcjs.sbj.cnipa.gov.cn` →「商标近似查询」，按对应类别与类似群逐词检索：",
        "",
    ]
    for pe in preexams:
        mark = pe["mark"]
        qlist = nc.similarity_queries(mark)
        lines.append(f"### `{mark}` — {RISK_LABELS[pe['risk']]}")
        if mark in specimen_paths:
            lines.append(f"- **黑白图样**：`{specimen_paths[mark]}`")
        for w in pe["warnings"]:
            lines.append(f"- ⚠️ {w}")
        for t in pe["tips"]:
            lines.append(f"- ✅ {t}")
        lines.append(f"- **建议检索词（逐一查重）**：" + " / ".join(f"`{q}`" for q in qlist))
        lines.append("")

    lines += [
        "---",
        "",
        "## 三、尼斯分类与标准 10 项勾选清单",
        "",
    ]
    for cls in classes:
        info = nc.NICE_CLASSES[cls]
        lines.append(f"### 第 {cls} 类：{info['name']}（核心群组：{', '.join(info['core_groups'])}）")
        lines.append("")
        lines.append("| 序号 | 类似群 | 标准商品 / 服务项目 |")
        lines.append("|---:|---|---|")
        for idx, (grp, item_name) in enumerate(info["items"], start=1):
            lines.append(f"| {idx} | `{grp}` | {item_name} |")
        lines.append("")

    lines += [
        "---",
        "",
        "## 四、中国商标网自助提交流程（约 15 分钟/件）",
        "",
        "1. 登录 `https://sbj.cnipa.gov.cn` →「商标网上服务系统」完成主体注册与认证。",
        "2. 进入「商标注册申请」→ 选择申请人主体与上传营业执照（个体户同时上传身份证）。",
        "3. **商标声明**：纯文字黑白申报一般不勾选「以三维标志/颜色组合/声音标志申请」，图样选择本目录 `specimens/` 下的黑白 JPG。",
        "4. **商品/服务项目**：按第三节或 `items.csv` 逐一检索并勾选 10 个标准项（确保不超过 10 项避免超项费）。",
        "5. 提交后在线完成缴费（¥270/类），保存好**申请号**并用 `track_trademarks.py add` 录入台账。",
        "6. 警惕提交后的营销电话与“公告费/证书费”诈骗短信：官方除 270 元官费外无任何额外费用。",
        "",
    ]

    md_path = out_dir / "filing-plan.md"
    md_path.write_text("\n".join(lines), encoding="utf-8")
    return {
        "plan_md": str(md_path),
        "items_csv": str(csv_path),
        "specimens": specimen_paths,
        "fee": fee,
        "classes": classes,
        "brands": brands,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="生成中国商标自助申报完整方案、CSV 项目表与黑白图样")
    parser.add_argument("--brand", help="单个商标名称")
    parser.add_argument("--brands", help="多个商标名称（逗号分隔）")
    parser.add_argument(
        "--preset",
        choices=sorted(nc.INDUSTRY_PRESETS),
        default="app",
        help="行业分类预设（默认 app）",
    )
    parser.add_argument("--classes", default="", help="自定义类别，逗号分隔（如 9,42,35）；设置后覆盖 preset 默认类别")
    parser.add_argument("--include-defense", action="store_true", help="在 preset 核心类之外同时纳入防御类别")
    parser.add_argument(
        "--applicant-type",
        choices=["company", "sole"],
        default="company",
        help="申请主体：company（公司）或 sole（个体工商户）",
    )
    parser.add_argument("--make-specimens", action="store_true", help="同时生成 1000×1000 合标黑白 JPG 图样")
    parser.add_argument("--upper-latin", action="store_true", help="生成图样时纯英文自动转大写")
    parser.add_argument("--out", default="./trademark-plan", help="输出目录（默认 ./trademark-plan）")
    args = parser.parse_args(argv)

    raw_brands = []
    if args.brand:
        raw_brands.append(args.brand)
    if args.brands:
        raw_brands.extend(args.brands.split(","))
    brands = [b.strip() for b in raw_brands if b.strip()]
    if not brands:
        raise SystemExit("请通过 --brand 或 --brands 提供至少一个商标名称")

    classes = resolve_classes(args.preset, args.classes, args.include_defense)
    result = build_plan(
        brands=brands,
        preset=args.preset,
        classes=classes,
        applicant_type=args.applicant_type,
        out_dir=Path(args.out),
        make_specimens=args.make_specimens,
        upper_latin=args.upper_latin,
    )
    print(f"方案已生成：{result['plan_md']}")
    print(f"小项明细表：{result['items_csv']}")
    if result["specimens"]:
        print(f"黑白图样：{len(result['specimens'])} 张 -> {Path(args.out) / 'specimens'}")
    f = result["fee"]
    print(f"官费预算：¥{f['total_cny']}（{f['num_marks']} 个商标 × {f['num_classes']} 个类别 × ¥{f['per_filing_cny']}）")
    return 0


if __name__ == "__main__":
    sys.exit(main())
