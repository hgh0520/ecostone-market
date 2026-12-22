"""예전 엑셀(TotalData 시트)의 거래를 data/ 로 옮긴다. 일회성 도구이며 여러 번 실행해도 중복되지 않는다.

엑셀에는 거래 ID가 없으므로, 반드시 collect.py 를 먼저 실행한 뒤 실행해야 겹치는 최근 거래가 걸러진다.
사용법: pip install openpyxl && python import_excel.py 에코스톤_판매내역.xlsx
"""
import re
import sys
from collections import Counter

from openpyxl import load_workbook

import collect


def parse_price(value):
    text = str(value).replace(" ", "").replace(",", "")
    m = re.fullmatch(r"(?:(\d+)억)?(?:(\d+)만)?(?:(\d+)(K)?)?", text)
    if not text or not m:
        raise ValueError(f"알 수 없는 가격: {value!r}")
    eok, man, rest, k = m.groups()
    return int(eok or 0) * 10**8 + int(man or 0) * 10**4 + int(rest or 0) * (1000 if k else 1)


def convert(name, grade, stat, awake, sold_at, price):
    awake = " ".join(str(awake or "").split())
    m = re.fullmatch(r"(.*?)\((\d+)\)", awake)  # 끝의 (숫자)는 남은 전용 해제 횟수
    awake, bound = (m[1].strip(), m[2]) if m else (awake, "")
    return (sold_at.strftime("%Y-%m-%d %H:%M:%S"), "", name, str(parse_price(price)), "",
            str(grade or ""), "", str(stat or ""), awake, bound)


def key(row):
    return row[0], row[2], row[8]  # 판매 시각, 타입, 각성 능력


def main(path):
    sheet = load_workbook(path, read_only=True)["TotalData"]
    rows = [convert(*r[:6]) for r in sheet.iter_rows(min_row=2, values_only=True) if r[0]]
    stored = Counter(key(r) for p in collect.DATA_DIR.glob("????-??.csv") for r in collect.read_rows(p))
    new = []
    for row in rows:
        if stored[key(row)]:
            stored[key(row)] -= 1
        else:
            new.append(row)
    collect.write_new(new)
    print(f"엑셀 {len(rows)}건 중 {len(new)}건 추가")


if __name__ == "__main__":
    main(sys.argv[1])
