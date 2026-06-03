import json
import time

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


def list_articles(book_id: str, synckey: int, skey: str) -> list:
    url = "https://i.weread.qq.com/book/articles"
    resp = httpx.get(
        url,
        params={
            "bookId": book_id,
            "version": 2,
            "vid": "206958429",
            "skey": skey,
            "offset": 0,
            "count": 1,
            "synckey": synckey,
        },
    )
    reviews = resp.json().get("reviews", [])
    if not reviews:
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


mp_list = [
    MP(name="北极星电力交易学社", book_id="MP_WXS_3191959537"),
    MP(name="光伏资讯", book_id="MP_WXS_3076412918"),
    MP(name="北极星太阳能光伏网", book_id="MP_WXS_2395007964"),
    MP(name="365光伏", book_id="MP_WXS_3235510851"),
    MP(name="光伏們", book_id="MP_WXS_3016566024"),
]


def to_markdown(data: list) -> str:
    result = "# 📅 光伏资讯日报 · 2026-06-01\n"
    for item in data:
        result += f"## {item['mp_name']}\n\n"
        for article in item["articles"]:
            result += f"- [{article.title}](https://mp.weixin.qq.com/s/{article.id})\n"
        result += "\n"
    return result


def to_feishu(date: pendulum.DateTime, data: list) -> dict:
    elements = []
    for item in data:
        if elements:
            elements.append({"tag": "hr"})

        elements.append({"tag": "markdown", "content": f"**🔹 {item['mp_name']}**"})
        for article in item["articles"]:
            elements.append(
                {
                    "tag": "markdown",
                    "content": f"- [{article.title}](https://mp.weixin.qq.com/s/{article.id})",
                }
            )

    date_str = date.format("YYYY-MM-DD")
    return {
        "msg_type": "interactive",
        "card": {
            "schema": "2.0",
            "config": {"wide_screen_mode": True},
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": f"📅 光伏资讯日报 · {date_str}",
                },
                "template": "blue",
            },
            "body": {"elements": elements},
        },
    }


def push_to_feishu(date: pendulum.DateTime, data: list, webhooks: list[str]) -> None:
    card = to_feishu(date, data)
    for webhook in webhooks:
        response = httpx.post(webhook, json=card)
        if response.status_code != 200:
            print(
                f"Failed to push to {webhook}: {response.status_code} {response.text}"
            )
        else:
            print(f"Successfully pushed to {webhook}")


def save_data(date: str, data: list[MPArticles]):
    with open(f"./data/{date}.json", "w") as f:
        d = [item.model_dump() for item in data]
        json.dump(d, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    with open("./tmp/weread_skey.txt") as f:
        skey = f.read().strip()
    print(f"Using skey: {skey}")

    data = []
    yesterday = pendulum.yesterday()
    date = yesterday.format("YYYY-MM-DD")
    print(f"Fetching articles for yesterday ({date})...")
    for mp in mp_list:
        print(f"Fetching articles for {mp.name}...")
        articles = list_articles(mp.book_id, int(yesterday.timestamp()), skey)
        data.append(MPArticles(mp_name=mp.name, articles=articles))
        time.sleep(1)

    save_data(date, data)

    webhook1 = "https://open.feishu.cn/open-apis/bot/v2/hook/3812685e-8d9a-4ccd-adeb-9bf6b4b4c238"
    webhook2 = "https://open.feishu.cn/open-apis/bot/v2/hook/ee843415-b882-4572-98ed-31f3cd408fb8"
    push_to_feishu(yesterday, data, [webhook1, webhook2])
