#!/usr/bin/env python3
"""中国商标申请进度与到期台账管理工具（本地 JSON，零第三方依赖）。

用法：
  python3 track_trademarks.py add --name "KOVAFLOW" --class 9 --app-no "81234567" --filed-date "2026-12-23" --status filed
  python3 track_trademarks.py update --name "KOVAFLOW" --class 9 --status published --published-date "2027-06-01" --note "初审公告期"
  python3 track_trademarks.py list [--format md|json]
  python3 track_trademarks.py remove --name "KOVAFLOW" --class 9
"""

from __future__ import annotations

import argparse
import calendar
import json
import sys
from datetime import date, timedelta
from pathlib import Path

DEFAULT_STORE = Path.home() / ".cn-trademark" / "portfolio.json"

VALID_STATUSES = {
    "planned": "待查重/待提交",
    "filed": "已提交网申",
    "accepted": "已下受理通知书(TM)",
    "published": "初审公告中(3个月)",
    "registered": "已注册拿证(®)",
    "refused": "驳回/部分驳回",
    "abandoned": "已放弃",
}


def validate_iso_date(val: str | None, label: str) -> str | None:
    if val is None or val == "":
        return val
    try:
        date.fromisoformat(val)
    except ValueError as exc:
        raise SystemExit(f"{label} 日期格式错误（应为 YYYY-MM-DD）：{val}") from exc
    return val


def add_months(d: date, months: int) -> date:
    total = d.month - 1 + months
    year = d.year + total // 12
    month = total % 12 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(d.day, last_day))


def load_records(store_path: Path) -> list[dict]:
    if not store_path.exists():
        return []
    return json.loads(store_path.read_text(encoding="utf-8"))


def save_records(store_path: Path, records: list[dict]) -> None:
    store_path.parent.mkdir(parents=True, exist_ok=True)
    store_path.write_text(json.dumps(records, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def estimate_next_milestone(rec: dict) -> str:
    st = rec.get("status", "planned")
    filed = rec.get("filed_date", "")
    published = rec.get("published_date", "")
    reg = rec.get("registered_date", "")
    try:
        if st == "registered" and reg:
            d = date.fromisoformat(reg)
            renew = add_months(d, 120)
            return f"续展截止约 {renew.isoformat()}（提前12个月可续）"
        if st == "published" and published:
            d = date.fromisoformat(published)
            return f"公告期满 {add_months(d, 3).isoformat()}"
        if filed:
            d = date.fromisoformat(filed)
            if st == "filed":
                return f"预计受理 {(d + timedelta(days=35)).isoformat()}"
            if st == "accepted":
                return f"预计实质审查 {(d + timedelta(days=150)).isoformat()}"
            if st == "published":
                return f"预计公告期满 {(d + timedelta(days=270)).isoformat()}"
    except ValueError:
        pass
    return "—"


def _esc_md(val: object) -> str:
    return str(val or "—").replace("|", "\\|").replace("\n", " ")


def format_markdown(records: list[dict]) -> str:
    if not records:
        return "暂无商标台账记录。"
    lines = [
        "| 商标名称 | 类别 | 申请号 | 状态 | 提交日期 | 关键节点预估 | 备注 |",
        "|---|---:|---|---|---|---|---|",
    ]
    for r in sorted(records, key=lambda x: (x.get("name", ""), int(x.get("nice_class", 0)))):
        st_label = VALID_STATUSES.get(r.get("status", ""), r.get("status", ""))
        lines.append(
            f"| {_esc_md(r.get('name', ''))} | 第{r.get('nice_class', '')}类 | {_esc_md(r.get('app_no'))} "
            f"| {_esc_md(st_label)} | {_esc_md(r.get('filed_date'))} | {_esc_md(estimate_next_milestone(r))} | {_esc_md(r.get('note'))} |"
        )
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="中国商标申请与续展台账管理")
    parser.add_argument("--store", default=str(DEFAULT_STORE), help=f"台账文件路径（默认 {DEFAULT_STORE}）")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_add = sub.add_parser("add", help="新增一条商标记录（同名同类别已存在时需传 --force 或改用 update）")
    p_add.add_argument("--name", required=True, help="商标名称")
    p_add.add_argument("--class", dest="nice_class", type=int, required=True, help="尼斯类别（如 9 / 42）")
    p_add.add_argument("--app-no", default="", help="官方申请号")
    p_add.add_argument("--applicant", default="", help="申请主体名称")
    p_add.add_argument("--filed-date", default="", help="提交日期 YYYY-MM-DD")
    p_add.add_argument("--published-date", default="", help="初审公告日期 YYYY-MM-DD")
    p_add.add_argument("--registered-date", default="", help="核准注册日期 YYYY-MM-DD")
    p_add.add_argument("--status", choices=sorted(VALID_STATUSES), default="planned")
    p_add.add_argument("--note", default="", help="备注")
    p_add.add_argument("--force", action="store_true", help="强制覆盖同名同类别的已有记录")

    p_upd = sub.add_parser("update", help="更新已有记录状态或信息")
    p_upd.add_argument("--name", required=True)
    p_upd.add_argument("--class", dest="nice_class", type=int, required=True)
    p_upd.add_argument("--app-no", default=None)
    p_upd.add_argument("--filed-date", default=None)
    p_upd.add_argument("--published-date", default=None)
    p_upd.add_argument("--registered-date", default=None)
    p_upd.add_argument("--status", choices=sorted(VALID_STATUSES), default=None)
    p_upd.add_argument("--note", default=None)

    p_list = sub.add_parser("list", help="列出全部商标台账")
    p_list.add_argument("--format", choices=["md", "json"], default="md")

    p_rm = sub.add_parser("remove", help="删除一条记录")
    p_rm.add_argument("--name", required=True)
    p_rm.add_argument("--class", dest="nice_class", type=int, required=True)

    args = parser.parse_args(argv)
    store = Path(args.store)
    records = load_records(store)

    if args.cmd == "add":
        validate_iso_date(args.filed_date, "--filed-date")
        validate_iso_date(args.published_date, "--published-date")
        validate_iso_date(args.registered_date, "--registered-date")
        exists = any(r.get("name") == args.name and int(r.get("nice_class", -1)) == args.nice_class for r in records)
        if exists and not args.force:
            raise SystemExit(f"记录已存在：{args.name}（第{args.nice_class}类），请使用 update 更新或追加 --force 覆盖")
        records = [r for r in records if not (r.get("name") == args.name and int(r.get("nice_class", -1)) == args.nice_class)]
        records.append(
            {
                "name": args.name,
                "nice_class": args.nice_class,
                "app_no": args.app_no,
                "applicant": args.applicant,
                "filed_date": args.filed_date,
                "published_date": args.published_date,
                "registered_date": args.registered_date,
                "status": args.status,
                "note": args.note,
            }
        )
        save_records(store, records)
        print(f"已保存：{args.name}（第{args.nice_class}类）[{args.status}]")
        return 0

    if args.cmd == "update":
        validate_iso_date(args.filed_date, "--filed-date")
        validate_iso_date(args.published_date, "--published-date")
        validate_iso_date(args.registered_date, "--registered-date")
        hit = next((r for r in records if r.get("name") == args.name and int(r.get("nice_class", -1)) == args.nice_class), None)
        if not hit:
            raise SystemExit(f"找不到记录：{args.name}（第{args.nice_class}类）")
        for field in ("app_no", "filed_date", "published_date", "registered_date", "status", "note"):
            val = getattr(args, field)
            if val is not None:
                hit[field] = val
        save_records(store, records)
        print(f"已更新：{args.name}（第{args.nice_class}类）")
        return 0

    if args.cmd == "remove":
        before = len(records)
        records = [r for r in records if not (r.get("name") == args.name and int(r.get("nice_class", -1)) == args.nice_class)]
        if len(records) == before:
            raise SystemExit(f"找不到记录：{args.name}（第{args.nice_class}类）")
        save_records(store, records)
        print(f"已删除：{args.name}（第{args.nice_class}类）")
        return 0

    if args.cmd == "list":
        if args.format == "json":
            print(json.dumps(records, ensure_ascii=False, indent=2))
        else:
            print(format_markdown(records))
        return 0

    return 0


if __name__ == "__main__":
    sys.exit(main())
