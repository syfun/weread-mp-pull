import json
import sys
from pathlib import Path

import httpx

CONFIG_PATH = Path(__file__).parent / "config.json"


def load_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as f:
        return json.load(f)


def get_mp_books(token: str) -> list[dict]:
    """获取书架中的公众号"""
    resp = httpx.post(
        "https://i.weread.qq.com/api/agent/gateway",
        json={"api_name": "/shelf/sync", "skill_version": "1.0.3", "synckey": 0},
        headers={"Authorization": f"Bearer {token}"},
    )
    resp.raise_for_status()

    data = resp.json()
    result = []
    for book in data.get("books", []):
        if not book["bookId"].startswith("MP_WXS"):
            continue
        result.append({"book_id": book["bookId"], "name": book["title"]})

    return result


def save_mp_list(mp_list: list[dict]) -> None:
    """将公众号列表写入 config.json"""
    config = load_config()
    config["mp_list"] = mp_list
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print(f"已将 {len(mp_list)} 个公众号写入 config.json")


if __name__ == "__main__":
    config = load_config()
    token = config.get("skill_api_key", "")
    if not token:
        print("skill_api_key not found in config.json", file=sys.stderr)
        sys.exit(1)

    print("正在获取书架中的公众号...")
    books = get_mp_books(token)

    for b in books:
        print(f"  - {b['name']} ({b['book_id']})")

    save_mp_list(books)
