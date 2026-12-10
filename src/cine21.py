"""씨네21 박스오피스 Top10 + 상세페이지(기본 정보, 전문가 20자평) 스크래핑.

노트북 1장과 같은 로직을 스크립트로 옮긴 것이다.
"""
import re
import time
from urllib.parse import parse_qs, urljoin, urlparse

import numpy as np
import pandas as pd
import requests
from bs4 import BeautifulSoup

from .config import CINE21, HEADERS, SLEEP_SEC

session = requests.Session()
session.headers.update(HEADERS)


def get_soup(url, retries=2):
    """User-Agent 지정 + 요청 간격 + 제한된 재시도로 페이지를 받아 BeautifulSoup으로 돌려준다."""
    for attempt in range(retries + 1):
        try:
            res = session.get(url, timeout=10)
            res.raise_for_status()
            res.encoding = res.apparent_encoding or "utf-8"
            return BeautifulSoup(res.text, "html.parser")
        except requests.RequestException as e:
            print(f"  요청 실패({attempt + 1}/{retries + 1}): {url} → {e}")
            time.sleep(SLEEP_SEC * 2)
        finally:
            time.sleep(SLEEP_SEC)
    return None


def movie_id_of(href):
    return parse_qs(urlparse(href).query).get("movie_id", [None])[0]


def to_count(s):
    """'321,743명' → 321743"""
    if s is None:
        return np.nan
    digits = re.sub(r"[^\d]", "", str(s))
    return int(digits) if digits else np.nan


def text_of(el):
    return el.get_text(" ", strip=True) if el else None


# ── 메인 페이지 ──────────────────────────────────────────────

def find_boxoffice_container(soup):
    """텍스트가 '박스오피스'인 섹션 제목의 부모 블록 (같은 카드가 다른 섹션에도 쓰이므로 범위를 좁힌다)."""
    title = next(p for p in soup.select("p.submain_title") if "박스오피스" in p.get_text())
    return title.parent


def parse_box_item(item):
    a = item.select_one('a[href*="movie_id="]')
    etc = [p.get_text(strip=True) for p in item.select(".etc_info p")]
    # etc_info의 <p>에는 라벨이 없어서 "무엇으로 시작하나"로 구분한다
    # 첫 숫자는 KOBIS 일 관객보다 훨씬 커서 주간 관객으로 추정된다 (열 이름은 노트북과 맞춤)
    daily = next((t for t in etc if not re.match(r"(누적|개봉)", t)), None)
    acc = next((t for t in etc if t.startswith("누적")), None)
    opn = next((t for t in etc if t.startswith("개봉")), None)
    num = text_of(item.select_one(".star_wrap .num"))
    return {
        "rank": int(text_of(item.select_one(".rank"))),
        "title": text_of(item.select_one("p.title")),
        "cine21_rating": float(num) if num else np.nan,
        "daily_audience": to_count(daily),
        "total_audience": to_count(acc),
        "open_date": re.search(r"\d{4}-\d{2}-\d{2}", opn).group() if opn else None,
        # 상세페이지가 아직 없는 영화는 movie_id 링크가 없다 → None
        "movie_id": movie_id_of(a["href"]) if a else None,
        "url": urljoin(CINE21, a["href"]) if a else None,
    }


def scrape_top10():
    soup = get_soup(CINE21)
    box = find_boxoffice_container(soup)
    items = box.select(".list_with_upthumb_item")
    return (pd.DataFrame([parse_box_item(it) for it in items])
            .drop_duplicates(["movie_id", "title"]).sort_values("rank").head(10).reset_index(drop=True))


# ── 상세페이지 ──────────────────────────────────────────────

INFO_COLS = {"개봉": "open_date_d", "등급": "grade", "시간": "runtime", "관객": "audience_d",
             "장르": "genre", "국가": "nation", "감독": "director", "출연": "cast"}


def parse_basic_info(soup):
    info = {}
    for li in soup.select("ul.info_list > li"):
        label_el = li.select_one("p.title")
        if not label_el:
            continue
        col = INFO_COLS.get(label_el.get_text(strip=True))
        if not col or col in info:          # '개봉'이 두 번 나오면 첫 번째 값만 사용
            continue
        links = [a.get_text(strip=True) for a in li.find_all("a")]
        if links:                            # 감독·출연은 사람마다 <a>
            value = ", ".join(links[:5])
        else:
            label_el.extract()               # 라벨을 떼어내야 값만 남는다
            value = li.get_text(" ", strip=True)
        info[col] = value
    if "runtime" in info:
        m = re.search(r"\d+", info["runtime"])
        info["runtime"] = int(m.group()) if m else np.nan
    if "audience_d" in info:
        info["audience_d"] = to_count(info["audience_d"])
    for cls, col in [("star_cine21", "expert_avg_page"), ("star_netizen", "netizen_rating")]:
        num = soup.select_one(f".{cls} .num")
        txt = num.get_text(strip=True) if num else ""
        info[col] = float(txt) if txt else np.nan
    return info


def parse_expert_reviews(soup):
    rows = []
    for li in soup.select("ul.expert_star_list > li"):   # <li> 하나 = 평론가 한 명
        num = text_of(li.select_one(".reviewer .num"))
        rows.append({
            "critic": text_of(li.select_one(".reviewer .name")),
            "expert_score": float(num) if num else np.nan,
            "comment": text_of(li.select_one(".review")),
        })
    return rows


def scrape_details(top10):
    """Top10 각 영화의 상세페이지를 돌며 movies, reviews 두 DataFrame을 만든다."""
    detail_rows, review_rows = [], []
    for _, m in top10.iterrows():
        if pd.isna(m.movie_id):              # None은 DataFrame에서 NaN이 된다
            print(f"{m['rank']:>2}. {m.title} | 상세페이지 없음 → 건너뜀")
            continue
        soup = get_soup(f"{CINE21}/movie/info/?movie_id={m.movie_id}")
        if soup is None:
            continue
        info = parse_basic_info(soup)
        reviews = parse_expert_reviews(soup)
        detail_rows.append({"movie_id": m.movie_id, **info, "n_expert": len(reviews)})
        review_rows += [{"movie_id": m.movie_id, "title": m.title, **r} for r in reviews]
        print(f"{m['rank']:>2}. {m.title} | {info.get('genre')} | 20자평 {len(reviews)}개")

    details = pd.DataFrame(detail_rows)
    reviews = pd.DataFrame(review_rows, columns=["movie_id", "title", "critic", "expert_score", "comment"])
    movies = top10.merge(details, on="movie_id", how="left")
    movies["open_date"] = movies["open_date"].fillna(movies.get("open_date_d"))
    movies["total_audience"] = movies["total_audience"].fillna(movies.get("audience_d"))
    exp = reviews.groupby("movie_id")["expert_score"].agg(expert_mean="mean", expert_n="count").reset_index()
    return movies.merge(exp, on="movie_id", how="left"), reviews
