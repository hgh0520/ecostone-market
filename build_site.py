"""data/*.csv 를 웹 페이지용으로 묶어 _site/ 를 만든다."""
import csv
import json
import re
import shutil
from datetime import datetime
from pathlib import Path

import collect

SITE = Path(__file__).parent / "_site"


def split_awake(text):
    """'랜스 차지 대미지 18 레벨 (54.00 )' -> ('랜스 차지 대미지', 18)"""
    m = re.match(r"(.*?) (\d+) 레벨", text)
    return (m[1], int(m[2])) if m else (text, 0)


def main():
    rows = sorted(r for p in collect.DATA_DIR.glob("????-??.csv") for r in collect.read_rows(p))
    types, awakes = {}, {}
    out = []
    for time, _, name, price, count, grade, _, stat, awake, bound in rows:
        awake_name, level = split_awake(awake)
        out.append([
            int(datetime.strptime(time, "%Y-%m-%d %H:%M:%S").replace(tzinfo=collect.KST).timestamp()),
            types.setdefault(name, len(types)), int(price), int(grade or 0), int(stat or 0),
            awakes.setdefault(awake_name, len(awakes)), level, int(bound) if bound else -1,
        ])
    SITE.mkdir(exist_ok=True)
    (SITE / "data.json").write_text(json.dumps({
        "updated": int(datetime.now().timestamp()),
        "types": list(types), "awakes": list(awakes), "rows": out,
    }, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    with (SITE / "ecostone.csv").open("w", encoding="utf-8-sig", newline="") as f:
        csv.writer(f).writerows([collect.COLUMNS, *reversed(rows)])
    shutil.copy(Path(__file__).parent / "index.html", SITE)
    print(f"{len(out)}건")


if __name__ == "__main__":
    main()
