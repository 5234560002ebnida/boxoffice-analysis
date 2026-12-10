"""프로젝트 공통 설정.

KOBIS 인증키는 코드에 직접 쓰지 않고 프로젝트 루트의 `.env` 파일에서 읽는다.
`.env`는 `.gitignore`에 들어 있어 깃허브에 올라가지 않는다.
"""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"

load_dotenv(ROOT / ".env")

CINE21 = "https://www.cine21.com"
KOBIS_BASE = "http://www.kobis.or.kr/kobisopenapi/webservice/rest"

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"),
    "Accept-Language": "ko-KR,ko;q=0.9",
}
SLEEP_SEC = 1.0   # 씨네21 요청 간격(초)
DAYS = 28         # KOBIS 수집 기간(일)


def get_kobis_key() -> str:
    """`.env`의 KOBIS_KEY를 돌려준다. 없으면 설정 방법을 알려주고 멈춘다."""
    key = os.getenv("KOBIS_KEY")
    if not key:
        raise RuntimeError(
            "KOBIS_KEY가 없습니다. 프로젝트 루트에서 `.env.example`을 `.env`로 복사한 뒤 "
            "`KOBIS_KEY=발급받은_인증키`를 입력하세요."
        )
    return key
