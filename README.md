# 평균적인 삶은 왜 평균 이하로 느껴지는가 — 시각화 대시보드

객관적 중산층과 주관적 중산층의 격차를 다룬 Streamlit 웹사이트입니다.

## 구성 파일
- `app.py` — 웹사이트 본체 (모노크롬 디자인 · Plotly 시각화)
- `content.py` — 워드 원문 텍스트 (본문/해석은 원문 그대로)
- `class_gap.db` — 원본 SQLite DB (변형 없이 그대로 사용: gageum · uisik · kgss)
- `requirements.txt` — 의존성

## 실행
```bash
pip install -r requirements.txt
streamlit run app.py
```
브라우저에서 자동으로 열립니다. 좌측 사이드바로 섹션을 이동합니다.

## 섹션
00 표지(분석 로드맵) · 01 문제제기 · 02 선행연구 검토 · 03 데이터 선정 ·
04 전처리·방법 · 05 분석·시각화 · 06 결론과 제언 · 07 참고문헌

모든 수치는 `class_gap.db` 원자료에서 실시간 계산됩니다.
