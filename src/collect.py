"""데이터 수집 실행 스크립트.

프로젝트 루트에서:
    python -m src.collect            # 씨네21 + KOBIS 전부
    python -m src.collect --only cine21
    python -m src.collect --only kobis

결과는 data/ 폴더에 CSV로 저장된다 (노트북 3장부터는 이 CSV를 읽어 분석).
"""
import argparse

from . import cine21, kobis
from .config import DATA_DIR


def save(df, name):
    DATA_DIR.mkdir(exist_ok=True)
    path = DATA_DIR / name
    df.to_csv(path, index=False, encoding="utf-8-sig")
    print(f"  저장: {path.relative_to(DATA_DIR.parent)} ({len(df)}행)")


def run_cine21():
    print("[씨네21] 메인 박스오피스 Top10")
    top10 = cine21.scrape_top10()
    print("[씨네21] 상세페이지")
    movies, reviews = cine21.scrape_details(top10)
    save(movies, "cine21_movies.csv")
    save(reviews, "cine21_reviews.csv")


def run_kobis():
    dates = kobis.recent_dates()
    print(f"[KOBIS] {dates[0]} ~ {dates[-1]}")
    daily = kobis.collect_daily(dates)
    save(daily, "kobis_daily.csv")
    save(kobis.collect_nation_daily(dates), "kobis_nation_daily.csv")
    save(kobis.collect_movie_info(daily["movieCd"].unique()), "kobis_movie_info.csv")
    print(f"[KOBIS] API 호출 {kobis.API_CALLS}회 (일 한도 3,000회)")


def main():
    parser = argparse.ArgumentParser(description="씨네21·KOBIS 데이터 수집")
    parser.add_argument("--only", choices=["cine21", "kobis"])
    args = parser.parse_args()
    if args.only != "kobis":
        run_cine21()
    if args.only != "cine21":
        run_kobis()


if __name__ == "__main__":
    main()
