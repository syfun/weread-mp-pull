import subprocess
import sys

# 改成你实际的网络服务名，Wi-Fi 或有线 Ethernet
NETWORK_SERVICE = "Wi-Fi"
PROXY_HOST = "127.0.0.1"
PROXY_PORT = "8080"


def _run(cmd):
    # 首次设置可能需要 sudo 密码，普通用户有时也能改
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[WARN] {' '.join(cmd)}\n{result.stderr}", file=sys.stderr)
    else:
        print(f"[OK] {' '.join(cmd)}")


def set_proxy(host=PROXY_HOST, port=PROXY_PORT):
    """开启 HTTP/HTTPS 系统代理指向 mitmdump"""
    _run(["networksetup", "-setwebproxy", NETWORK_SERVICE, host, port])
    _run(["networksetup", "-setsecurewebproxy", NETWORK_SERVICE, host, port])
    _run(["networksetup", "-setwebproxystate", NETWORK_SERVICE, "on"])
    _run(["networksetup", "-setsecurewebproxystate", NETWORK_SERVICE, "on"])
    print(f"✅ 系统代理已设为 {host}:{port}")


def clear_proxy():
    """关闭系统代理（不清空地址，只是关闭开关）"""
    _run(["networksetup", "-setwebproxystate", NETWORK_SERVICE, "off"])
    _run(["networksetup", "-setsecurewebproxystate", NETWORK_SERVICE, "off"])
    print("✅ 系统代理已关闭")


if __name__ == "__main__":
    action = sys.argv[1] if len(sys.argv) > 1 else "on"
    if action in ("on", "set"):
        set_proxy()
    elif action in ("off", "clear"):
        clear_proxy()
    else:
        print("用法: python sys_proxy.py [on|off]")
