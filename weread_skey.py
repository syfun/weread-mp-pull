"""
mitmdump -s weread_skey.py -p 8080
匹配 i.weread.qq.com/login 的响应，提取 JSON 中的 skey
或者匹配其他i.weread.qq.com接口，从请求 header 中提取 skey
捕获后输出到 stdout，由 run.sh 解析为环境变量。
"""

import json

from mitmproxy import ctx, http


def emit_skey(skey: str) -> None:
    """输出 skey 到 stdout，供 shell 脚本解析"""
    print(f"__WEREAD_SKEY__={skey}")
    ctx.master.shutdown()


def parse_other(req, resp):
    # 如果响应中包含 errcode，说明 skey 已失效，跳过
    if _resp_has_errcode(resp):
        return

    skey = req.headers.get("skey")
    if skey:
        print("\n========== 从其他接口 捕获 weread skey ==========")
        print(f"skey: {skey}")
        print("=================================================\n")
        emit_skey(skey)


def _resp_has_errcode(resp) -> bool:
    """检查响应 JSON 中是否包含 errcode（表示 skey 无效）"""
    ct = resp.headers.get("content-type", "")
    if "application/json" not in ct:
        return False
    try:
        data = json.loads(resp.content)
    except (json.JSONDecodeError, TypeError):
        return False
    return "errcode" in data


def parse_login(req, resp):
    ct = resp.headers.get("content-type", "")
    if "application/json" not in ct:
        return

    try:
        data = json.loads(resp.content)
    except (json.JSONDecodeError, TypeError):
        return

    skey = data.get("skey")

    if skey:
        print("\n========== 从 login 接口 捕获 weread skey ==========")
        print(f"skey: {skey}")
        print("====================================================\n")
        emit_skey(skey)


def response(flow: http.HTTPFlow) -> None:
    req = flow.request
    resp = flow.response

    if "i.weread.qq.com" not in req.pretty_host:
        return

    if "/login" in req.path:
        parse_login(req, resp)

    parse_other(req, resp)
