**한국어** | [日本語](README.ja.md) | [English](README.en.md)

# 🎬 박스오피스 데이터 수집·분석 (씨네21 × KOBIS)

씨네21 웹 스크래핑으로 박스오피스 Top10과 전문가 20자평을 모으고, KOBIS 오픈API로 최근 28일 일별 박스오피스를 수집해 함께 분석한 프로젝트입니다.

- **수집 시점**: 2026-12-04 (KOBIS 기간 2026-11-06 ~ 2026-12-03)
- **분석**: EDA(Q1~Q4), 20자평 텍스트 분석, 일별 관객 시계열 분석

## 폴더 구조

```
.
├── data/                       # 수집한 CSV (노트북 3장부터 이 파일을 읽어 분석)
│   ├── cine21_movies.csv       # 씨네21 Top10 + 상세 정보
│   ├── cine21_reviews.csv      # 전문가 별점·20자평 (26개)
│   ├── kobis_daily.csv         # KOBIS 일별 박스오피스 (28일 × Top10)
│   ├── kobis_nation_daily.csv  # 한국/외국 영화 구분 일별 관객·매출
│   └── kobis_movie_info.csv    # 기간 내 영화 39편 상세정보
├── notebooks/
│   └── boxoffice_analysis.ipynb  # 수집 → EDA → 텍스트 → 시계열 → 결론 (실행 결과 포함)
├── src/                        # 수집 코드를 스크립트로 정리한 버전
│   ├── config.py               # 경로·설정, .env에서 KOBIS 키 읽기
│   ├── cine21.py               # 씨네21 스크래핑
│   ├── kobis.py                # KOBIS API 호출
│   └── collect.py              # 실행: python -m src.collect
├── .env.example                # API 키 입력 양식 (실제 키는 .env에, 깃허브에는 안 올라감)
├── .gitignore
└── requirements.txt
```

## 실행 방법

```bash
# 1) 패키지 설치
pip install -r requirements.txt

# 2) API 키 설정: .env.example을 복사해 .env를 만들고 실제 키 입력
cp .env.example .env
#    .env 안에서  KOBIS_KEY=발급받은_인증키

# 3) (선택) 데이터 새로 수집 → data/ 의 CSV를 덮어씀
python -m src.collect               # 전체
python -m src.collect --only cine21 # 씨네21만
python -m src.collect --only kobis  # KOBIS만

# 4) 분석 노트북 실행
jupyter notebook notebooks/boxoffice_analysis.ipynb
```

> `data/`에 수집 결과가 이미 들어 있으므로, 키 없이도 노트북 **3장(EDA)부터** 바로 실행할 수 있습니다.
> KOBIS 인증키는 [KOBIS 오픈API](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do)에서 발급받습니다.

## 수집 방법

| 출처 | 방법 | 내용 |
|---|---|---|
| 씨네21 | `requests` + `BeautifulSoup` | 메인 박스오피스 Top10 → 각 상세페이지의 장르·등급·상영시간·국가·감독, 전문가/관객 별점, 전문가 20자평 |
| KOBIS | 오픈API (JSON) | 일별 박스오피스 28일, 국적(K/F) 구분 박스오피스, 영화 상세정보 — 총 123회 호출 |

크롤링 에티켓: `robots.txt` 확인, User-Agent 지정, 요청 간 1초(API 0.3초) 대기, 재시도 최대 2회.

## 주요 결과

| 질문 | 결과 |
|---|---|
| **Q1.** 상위 영화의 특징 | 씨네21 Top10 최다 장르는 애니메이션(4편)이지만, 28일 관객 비중 1위는 미스터리(39.3%) → "많이 개봉하는 장르"와 "관객이 몰리는 장르"가 다름 |
| **Q2.** 평론가 별점과 흥행 | 스피어만 ρ = −0.54 (n=7). 재개봉작·장기상영작 영향이 커서 경향으로만 해석 |
| **Q3.** 스크린 수와 흥행 | 스크린–관객 log 상관 r = 0.62. 1위 영화가 Top10 관객의 평균 35% 차지. 상영 1회당 관객은 공연 실황(임영웅)이 가장 높음 |
| **Q4.** 한국 vs 외국 영화 | 한국 영화 점유율 평균 44.6% (18.1% ~ 66.5%). 11/18 「폭설」 개봉 이후 역전 |
| 텍스트 | TF-IDF로 영화별 특징 키워드 추출 (예: 치이카와 → 살벌·다크·동화, 폴2 → 추락·아찔·배짱) |
| 시계열 | 주말 관객은 평일의 2.6배. SARIMA(MAPE 26.6%)보다 "지난주 같은 요일" 기준선(19.7%)이 더 정확 |

## 한계

- 씨네21 Top10은 한 시점 스냅샷이고 표본이 10편이라 상관분석은 경향 확인 수준입니다.
- 씨네21 메인 카드의 첫 숫자(`daily_audience`)는 KOBIS 일 관객보다 훨씬 커서 **주간 관객으로 추정**됩니다. 분석에는 누적 관객을 사용했습니다.
- Q2 경과일 보정에서 재개봉작은 원래 개봉일 기준으로 계산되어 왜곡됩니다(예: 이터널 선샤인).
- KOBIS 일별 박스오피스는 Top10만 제공하므로 합계 관객은 전체 시장이 아닌 상위 10편 합계입니다.
- 28일 시계열은 주간 패턴을 4번만 관측한 것이라 예측 불확실성이 큽니다.
- 사이트 구조가 바뀌면 스크래핑 선택자를 다시 확인해야 합니다.

## 데이터 출처

- [씨네21](https://www.cine21.com)
- [영화진흥위원회 KOBIS 오픈API](https://www.kobis.or.kr/kobisopenapi/homepg/main/main.do)
