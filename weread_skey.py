"""
mitmdump -s weread_skey.py -p 8080
匹配 i.weread.qq.com/login 的响应，提取 JSON 中的 skey
或者匹配其他i.weread.qq.com接口，从请求 header 中提前 skey
"""

import json

from mitmproxy import ctx, http


def parse_other(req, resp):
    skey = req.headers.get("skey")
    if skey:
        print("\n========== 从其他接口 捕获 weread skey ==========")
        print(f"skey: {skey}")
        print("=================================================\n")
        with open("./tmp/weread_skey.txt", "w") as f:
            f.write(str(skey))
        ctx.master.shutdown()
    else:
        print(f"{req.path} 已捕获但未从 header 中找到 skey 字段")


def prase_login(req, resp):
    # 2. 确保是 JSON 响应
    ct = resp.headers.get("content-type", "")
    if "application/json" not in ct:
        return

    try:
        data = json.loads(resp.content)
    except (json.JSONDecodeError, TypeError):
        return

    # 3. 尝试常见位置提取 skey（微信读书通常在顶层或 user 嵌套）
    skey = data.get("skey")

    if skey:
        print("\n========== 从 login 接口 捕获 weread skey ==========")
        print(f"skey: {skey}")
        print("====================================================\n")
        with open("./tmp/weread_skey.txt", "w") as f:
            f.write(str(skey))
        ctx.master.shutdown()
    else:
        print("[weread_login] JSON 已捕获但未找到 skey 字段，完整返回：")
        print(json.dumps(data, ensure_ascii=False, indent=2))


def response(flow: http.HTTPFlow) -> None:
    req = flow.request
    resp = flow.response

    if "i.weread.qq.com" not in req.pretty_host:
        return

    if "/login" in req.path:
        prase_login(req, resp)
    else:
        parse_other(req, resp)
