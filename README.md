# shell脚本

功能为：
1. 先执行 uv run sys_proxy.py on 开启系统代理
2. 执行  mitmdump -s weread_skey.py -p 8080并等待关闭
3. 执行 uv run sys_proxy.py off 关闭系统代理
4. 执行 uv run main.py