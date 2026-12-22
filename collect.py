"""에코스톤 판매 내역을 조회해 data/YYYY-MM.csv 에 누적한다 (GitHub Actions에서 주기 실행)."""
import csv
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

API_URL = "https://open.api.nexon.com/mabinogi/v1/auction/history"
CATEGORY = "에코스톤"
DATA_DIR = Path(__file__).parent / "data"
KST = timezone(timedelta(hours=9))
COLUMNS = ["판매 시각", "거래 ID", "에코스톤 타입", "개당 가격", "수량",
           "등급", "고유 능력", "고유 능력 수치", "각성 능력", "남은 전용 해제"]


def fetch(api_key):
    url = API_URL + "?" + urllib.parse.urlencode({"auction_item_category": CATEGORY})
    request = urllib.request.Request(
        url, headers={"x-nxopen-api-key": api_key, "User-Agent": "ecostone-collector"}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            body = json.load(response)
    except urllib.error.HTTPError as e:
        sys.exit(f"API 오류 {e.code}: {e.read().decode('utf-8', 'replace')[:500]}")
    except urllib.error.URLError as e:
        sys.exit(f"API 연결 실패: {e.reason}")
    if "auction_history" not in body:
        sys.exit(f"예상과 다른 API 응답: {str(body)[:500]}")
    return body["auction_history"]


def to_row(item):
    sold_at = datetime.fromisoformat(item["date_auction_buy"]).astimezone(KST)
    options = item.get("item_option") or []
    by_type = {o["option_type"]: o for o in options}

    def option(name, field="option_value"):
        # 각성 능력 값에는 줄바꿈이 섞여 있어 한 줄로 정리한다.
        return " ".join(str(by_type.get(name, {}).get(field) or "").split())

    return (
        sold_at.strftime("%Y-%m-%d %H:%M:%S"),
        str(item["auction_buy_id"]),
        item["item_name"],
        str(item["auction_price_per_unit"]),
        str(item["item_count"]),
        option("에코스톤 등급"),
        option("에코스톤 고유 능력", "option_sub_type"),
        option("에코스톤 고유 능력"),
        option("에코스톤 각성 능력"),
        option("남은 전용 해제 가능 횟수"),
    )


def read_rows(path):
    if not path.exists():
        return []
    with path.open(encoding="utf-8-sig", newline="") as f:
        return [tuple(row) for row in csv.reader(f)][1:]


def save(rows, data_dir=DATA_DIR):
    """아직 저장되지 않은 거래만 추가하고 추가한 건수를 반환한다."""
    stored_files = sorted(data_dir.glob("????-??.csv"))
    latest = max((r[0] for r in read_rows(stored_files[-1])), default="") if stored_files else ""
    if rows and latest and min(r[0] for r in rows) > latest:
        print(f"::warning::{latest} ~ {min(r[0] for r in rows)} 사이의 거래가 누락되었을 수 있습니다.")

    stored_ids = {r[1] for path in stored_files for r in read_rows(path)}
    new = [r for r in rows if r[1] not in stored_ids]
    write_new(new, data_dir)
    return len(new)


def write_new(rows, data_dir=DATA_DIR):
    """거래를 월별 파일에 시간순으로 끼워 넣는다."""
    by_month = defaultdict(list)
    for row in rows:
        by_month[row[0][:7]].append(row)

    data_dir.mkdir(exist_ok=True)
    for month, month_rows in by_month.items():
        path = data_dir / f"{month}.csv"
        merged = sorted(read_rows(path) + month_rows)
        # BOM(utf-8-sig)이 있어야 Excel에서 한글이 깨지지 않는다.
        with path.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, lineterminator="\n")
            writer.writerow(COLUMNS)
            writer.writerows(merged)


def main():
    api_key = os.environ.get("NEXON_API_KEY")
    if not api_key:
        sys.exit("NEXON_API_KEY 환경 변수가 없습니다.")
    rows = [to_row(item) for item in fetch(api_key)]
    if rows:
        print(f"조회 {len(rows)}건: {min(r[0] for r in rows)} ~ {max(r[0] for r in rows)}")
    print(f"추가 {save(rows)}건")


if __name__ == "__main__":
    main()
