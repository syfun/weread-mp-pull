"""
mitmdump -s weread_vid.py -p 8080
从请求 header 中捕获 vid，直接写入 config.json。
仅在首次配置时需要运行一次，vid 不会过期。
"""

import json

from mitmproxy import ctx, http


def save_to_config(vid: str) -> None:
    """将捕获的 vid 写入 config.json"""
    try:
        with open("config.json", encoding="utf-8") as f:
            config = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        print("[weread_vid] config.json not found or invalid, skipping")
        return

    if config.get("vid") == vid:
        return  # 无需重复写入

    config["vid"] = vid
    with open("config.json", "w", encoding="utf-8") as f:
        json.dump(config, f, indent=2, ensure_ascii=False)
    print("\n========== 捕获 weread vid 并写入 config.json ==========")
    print(f"vid: {vid}")
    print("========================================================\n")
    ctx.master.shutdown()


def response(flow: http.HTTPFlow) -> None:
    req = flow.request

    if "i.weread.qq.com" not in req.pretty_host:
        return

    vid = req.headers.get("vid")
    if vid:
        save_to_config(vid)
