import json
import subprocess
import sys
from pathlib import Path


def load_config() -> dict:
    config_path = Path(__file__).parent / "config.json"
    with open(config_path, encoding="utf-8") as f:
        return json.load(f)


def _run(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"[WARN] {' '.join(cmd)}\n{result.stderr}", file=sys.stderr)
    else:
        print(f"[OK] {' '.join(cmd)}")


def set_proxy(network_service: str, host: str, port: int):
    """开启 HTTP/HTTPS 系统代理指向 mitmdump"""
    port_str = str(port)
    _run(["networksetup", "-setwebproxy", network_service, host, port_str])
    _run(["networksetup", "-setsecurewebproxy", network_service, host, port_str])
    _run(["networksetup", "-setwebproxystate", network_service, "on"])
    _run(["networksetup", "-setsecurewebproxystate", network_service, "on"])
    print(f"✅ 系统代理已设为 {host}:{port}")


def clear_proxy(network_service: str):
    """关闭系统代理（不清空地址，只是关闭开关）"""
    _run(["networksetup", "-setwebproxystate", network_service, "off"])
    _run(["networksetup", "-setsecurewebproxystate", network_service, "off"])
    print("✅ 系统代理已关闭")


if __name__ == "__main__":
    config = load_config()
    network_service = config["network_service"]
    proxy_host = config["proxy_host"]
    proxy_port = config["proxy_port"]

    action = sys.argv[1] if len(sys.argv) > 1 else "on"
    if action in ("on", "set"):
        set_proxy(network_service, proxy_host, proxy_port)
    elif action in ("off", "clear"):
        clear_proxy(network_service)
    else:
        print("用法: python sys_proxy.py [on|off]")
