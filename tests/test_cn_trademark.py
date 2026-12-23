"""cn-trademark 技能脚本单元测试。"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

import pytest
from PIL import Image

SKILL_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = SKILL_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import generate_specimen as gs  # noqa: E402
import nice_catalog as nc  # noqa: E402
import plan_filing as pf  # noqa: E402
import track_trademarks as tt  # noqa: E402


def test_fee_calculation():
    f1 = nc.calculate_fee(1, [9, 42], 10)
    assert f1["total_filings"] == 2 and f1["total_cny"] == 540
    f2 = nc.calculate_fee(2, [9], 12)
    assert f2["per_filing_cny"] == 270 + 2 * 27
    assert f2["total_cny"] == 2 * (270 + 54)


def test_preexam_and_similarity_queries():
    coined = nc.preexam_mark("KOVAFLOW", classes=[9, 42])
    assert coined["risk"] == "low" and coined["script"] == "latin"
    assert any("0901" in tip for tip in coined["tips"])

    # 确保含 ai/app/pro 字母片段的普通英文词不会被误报为描述词
    assert nc.preexam_mark("SAILOR", classes=[35])["risk"] == "low"
    assert any("3501" in tip for tip in nc.preexam_mark("SAILOR", classes=[35])["tips"])
    assert nc.preexam_mark("HAPPY")["risk"] == "low"
    assert nc.preexam_mark("APPROVE")["risk"] == "low"

    # 单字中文为高风险，通用词为高风险，中英混排为中风险
    assert nc.preexam_mark("云")["risk"] == "high"
    assert nc.preexam_mark("记账本")["risk"] == "high"
    assert nc.preexam_mark("KOVA云")["risk"] == "medium"

    q_en = nc.similarity_queries("KOVA")
    assert "KOVA" in q_en and "KOVE" in q_en
    q_cn = nc.similarity_queries("青云笔记")
    assert "青云笔记" in q_cn and "青云" in q_cn and "青云笔" in q_cn


def test_generate_specimen_cnipa_compliance(tmp_path):
    for text in ("KOVAFLOW", "青云笔记", "星河手账"):
        out = tmp_path / f"{text}.jpg"
        info = gs.render_specimen(text, out, size=1000)
        assert out.exists()
        assert info["bytes"] <= gs.MAX_BYTES
        with Image.open(out) as im:
            assert im.format == "JPEG"
            assert im.mode == "RGB"
            assert im.size == (1000, 1000)
            assert im.info.get("dpi") == (300, 300)


def test_plan_filing_generates_md_csv_and_specimens(tmp_path):
    rc = pf.main(
        [
            "--brands",
            "KOVAFLOW,青云笔记",
            "--preset",
            "app",
            "--applicant-type",
            "sole",
            "--make-specimens",
            "--upper-latin",
            "--out",
            str(tmp_path),
        ]
    )
    assert rc == 0
    md = (tmp_path / "filing-plan.md").read_text(encoding="utf-8")
    assert "¥1080" in md and "KOVAFLOW" in md and "青云笔记" in md and "个体工商户" in md
    rows = list(csv.reader((tmp_path / "items.csv").open(encoding="utf-8-sig")))
    # 1 header + 2 brands * 2 classes * 10 items = 41 rows
    assert len(rows) == 41
    assert (tmp_path / "specimens" / "KOVAFLOW.jpg").exists()
    assert (tmp_path / "specimens" / "青云笔记.jpg").exists()


def test_tracker_crud_validation_and_milestones(tmp_path, capsys):
    store = tmp_path / "portfolio.json"
    assert tt.main(["--store", str(store), "add", "--name", "KOVAFLOW", "--class", "9", "--app-no", "81234567", "--filed-date", "2026-12-23", "--status", "filed"]) == 0

    # 重复 add 默认拦截，防止静默覆盖
    with pytest.raises(SystemExit):
        tt.main(["--store", str(store), "add", "--name", "KOVAFLOW", "--class", "9"])

    # 非法日期拦截
    with pytest.raises(SystemExit):
        tt.main(["--store", str(store), "update", "--name", "KOVAFLOW", "--class", "9", "--published-date", "2027/06/01"])

    # 初审公告日精准 +3 个月
    assert tt.main(["--store", str(store), "update", "--name", "KOVAFLOW", "--class", "9", "--status", "published", "--published-date", "2027-06-01"]) == 0
    capsys.readouterr()
    assert tt.main(["--store", str(store), "list", "--format", "md"]) == 0
    assert "2027-09-01" in capsys.readouterr().out

    # 31 日注册 10 年续展保持 31 日（不误降到 28 日）
    assert tt.main(["--store", str(store), "update", "--name", "KOVAFLOW", "--class", "9", "--status", "registered", "--registered-date", "2027-08-31", "--note", "主品牌|核心"]) == 0
    capsys.readouterr()
    assert tt.main(["--store", str(store), "list", "--format", "md"]) == 0
    out = capsys.readouterr().out
    assert "2037-08-31" in out and "主品牌\\|核心" in out

    assert tt.main(["--store", str(store), "remove", "--name", "KOVAFLOW", "--class", "9"]) == 0
    assert json.loads(store.read_text(encoding="utf-8")) == []


def test_skill_frontmatter_workbuddy_compliant():
    content = (SKILL_ROOT / "SKILL.md").read_text(encoding="utf-8")
    fm = content.split("---", 2)[1]
    for pat in (
        r"^name:\s*uyo-cn-trademark$",
        r"^version:\s*\d+\.\d+\.\d+$",
        r"^display_name:\s*\S+",
        r"^display_name_en:\s*\S+",
        r"^description:",
        r"^description_zh:\s*\S+",
        r"^description_en:\s*\S+",
        r"^author:\s*uyo$",
    ):
        assert re.search(pat, fm, re.M), f"Missing required frontmatter pattern: {pat}"
    zh = len(re.search(r"^examples_zh:\n((?:  - .+\n)+)", fm, re.M).group(1).strip().splitlines())
    en = len(re.search(r"^examples_en:\n((?:  - .+\n)+)", fm, re.M).group(1).strip().splitlines())
    assert zh == en and zh >= 2
