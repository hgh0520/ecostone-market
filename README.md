# 에코스톤 시세

마비노기 경매장의 에코스톤 거래를 넥슨 Open API로 15분마다 모아 웹 페이지로 보여줍니다.

- `collect.py`: 거래를 조회해 `data/YYYY-MM.csv`에 누적 (`NEXON_API_KEY` 필요)
- `build_site.py`: `data/`와 `index.html`로 `_site/` 생성
- `import_excel.py`: 예전 엑셀 기록을 옮기는 일회성 도구
- `.github/workflows/update.yml`: 수집, 저장, 배포 자동 실행

2024-10 ~ 2026-12의 거래 ID 없는 기록은 예전 엑셀에서 옮긴 것으로, 가격이 만 단위로 잘려 있고 각성 능력이 없는 거래는 빠져 있습니다.

데이터 출처: NEXON Open API
