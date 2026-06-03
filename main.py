import json
import os
import sys
import time
from pathlib import Path

import httpx
import pendulum
from pydantic import BaseModel


class MP(BaseModel):
    name: str
    book_id: str


class Article(BaseModel):
    id: str
    book_id: str
    mp_name: str
    title: str
    time: int


class MPArticles(BaseModel):
    mp_name: str
    articles: list[Article]


def list_articles(book_id: str, synckey: int, skey: str, vid: str) -> list:
    url = "https://i.weread.qq.com/book/articles"
    resp = httpx.get(
        url,
        params={
            "bookId": book_id,
            "version": 2,
            "vid": vid,
            "skey": skey,
            "offset": 0,
            "count": 1,
            "synckey": synckey,
        },
    )
    reviews = resp.json().get("reviews", [])
    if not reviews:
        print(f"no articles for {book_id}")
        return []

    articles = []
    for sub_review in reviews[0].get("subReviews", []):
        review = sub_review["review"]
        articles.append(
            Article(
                id=review["mpInfo"]["originalId"].replace("~", "_"),
                book_id=review["belongBookId"],
                mp_name=review["mpInfo"]["mp_name"],
                title=review["mpInfo"]["title"],
                time=review["mpInfo"]["time"],
            )
        )
    return articles


def to_feishu(date: str, data: list[MPArticles], title: str) -> dict:
    elements = []
    for item in data:
        if elements:
            elements.append({"tag": "hr"})

        elements.append({"tag": "markdown", "content": f"**🔹 {item.mp_name}**"})
        for article in item.articles:
            elements.append(
                {
                    "tag": "markdown",
                    "content": f"- [{article.title}](https://mp.weixin.qq.com/s/{article.id})",
                }
            )

    return {
        "msg_type": "interactive",
        "card": {
            "schema": "2.0",
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"📅 {title} · {date}",
                },
                "template": "blue",
            },
            "body": {"elements": elements},
        },
    }


def push_to_feishu(
    date: str, data: list[MPArticles], webhooks: list[str], title: str
) -> None:
    card = to_feishu(date, data, title)
    for webhook in webhooks:
        response = httpx.post(webhook, json=card)
        if response.status_code != 200:
            print(
                f"Failed to push to {webhook}: {response.status_code} {response.text}"
            )
        else:
            print(f"Successfully pushed to {webhook}")


def save_data(date: str, data: list[MPArticles]):
    output_dir = Path(__file__).parent / "data"
    output_dir.mkdir(parents=True, exist_ok=True)
    with open(output_dir / f"{date}.json", "w") as f:
        d = [item.model_dump() for item in data]
        json.dump(d, f, indent=2, ensure_ascii=False)


def load_config() -> dict:
    config_path = Path(__file__).parent / "config.json"
    if not config_path.exists():
        print(
            f"Config file not found: {config_path}\n"
            "Please copy config.example.json to config.json and fill in your values.",
            file=sys.stderr,
        )
        sys.exit(1)
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    config = load_config()
    vid = config["vid"]
    webhooks = config["webhooks"]
    mp_list = [MP(**item) for item in config["mp_list"]]

    skey = os.environ.get("WEREAD_SKEY", "")
    if not skey:
        print("WEREAD_SKEY environment variable not set", file=sys.stderr)
        sys.exit(1)
    print(f"Using skey: {skey[:8]}...")

    data = []
    yesterday = pendulum.yesterday()
    date = yesterday.format("YYYY-MM-DD")
    print(f"Fetching articles for yesterday ({date})...")
    for mp in mp_list:
        print(f"Fetching articles for {mp.name}...")
        articles = list_articles(mp.book_id, int(yesterday.timestamp()), skey, vid)
        data.append(MPArticles(mp_name=mp.name, articles=articles))
        time.sleep(1)

    save_data(date, data)

    push_to_feishu(date, data, webhooks, config.get("daily_title", "资讯日报"))
