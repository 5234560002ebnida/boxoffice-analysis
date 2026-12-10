"""KOBIS 오픈API: 일별 박스오피스, 국적 구분 박스오피스, 영화 상세정보.

노트북 2장과 같은 로직을 스크립트로 옮긴 것이다. 인증키는 `.env`에서 읽는다.
"""
import time
from datetime import datetime, timedelta

import pandas as pd
import requests

from .config import DAYS, KOBIS_BASE, get_kobis_key

API_CALLS = 0

NUM_COLS = ["rank", "rankInten", "audiCnt", "audiInten", "audiAcc", "salesAmt", "salesAcc",
            "salesShare", "salesInten", "scrnCnt", "showCnt", "audiChange", "salesChange"]


def kobis(path, **params):
    """KOBIS API 한 번 호출 (호출 간 0.3초 간격, 인증키 오류는 바로 알림)."""
    global API_CALLS
    res = requests.get(f"{KOBIS_BASE}/{path}", params={"key": get_kobis_key(), **params}, timeout=10)
    API_CALLS += 1
    time.sleep(0.3)
    data = res.json()
    if "faultInfo" in data:
        raise RuntimeError(data["faultInfo"])
    return data


def recent_dates(days=DAYS):
    """오늘은 집계 전이라 어제부터 거꾸로 days일 (오래된 날짜부터)."""
    yesterday = datetime.now() - timedelta(days=1)
    return [(yesterday - timedelta(days=i)).strftime("%Y%m%d") for i in range(days)][::-1]


def collect_daily(dates):
    rows = []
    for dt in dates:
        data = kobis("boxoffice/searchDailyBoxOfficeList.json", targetDt=dt)
        rows += [{"date": dt, **e} for e in data["boxOfficeResult"]["dailyBoxOfficeList"]]
    daily = pd.DataFrame(rows)
    for c in NUM_COLS:                       # API는 숫자를 문자열로 준다
        if c in daily:
            daily[c] = pd.to_numeric(daily[c], errors="coerce")
    daily["date"] = pd.to_datetime(daily["date"])
    daily["openDt"] = pd.to_datetime(daily["openDt"].str.strip(), errors="coerce")
    return daily


def collect_nation_daily(dates):
    """repNationCd=K(한국) / F(외국)로 국적별 Top10 관객·매출 합계."""
    rows = []
    for dt in dates:
        for code in ["K", "F"]:
            lst = kobis("boxoffice/searchDailyBoxOfficeList.json",
                        targetDt=dt, repNationCd=code)["boxOfficeResult"]["dailyBoxOfficeList"]
            rows.append({"date": dt, "nation": "한국" if code == "K" else "외국",
                         "audiCnt": sum(int(e["audiCnt"]) for e in lst),
                         "salesAmt": sum(int(e["salesAmt"]) for e in lst)})
    out = pd.DataFrame(rows)
    out["date"] = pd.to_datetime(out["date"])
    return out


def collect_movie_info(movie_codes):
    rows = []
    for cd in movie_codes:
        mi = kobis("movie/searchMovieInfo.json", movieCd=cd)["movieInfoResult"]["movieInfo"]
        rows.append({
            "movieCd": cd, "movieNm": mi.get("movieNm"),
            "showTm": pd.to_numeric(mi.get("showTm"), errors="coerce"),
            "genres": ", ".join(g["genreNm"] for g in mi.get("genres", [])),
            "nations": ", ".join(n["nationNm"] for n in mi.get("nations", [])),
            "watchGrade": (mi.get("audits") or [{}])[0].get("watchGradeNm"),
            "directors": ", ".join(d["peopleNm"] for d in mi.get("directors", [])),
        })
    return pd.DataFrame(rows)
