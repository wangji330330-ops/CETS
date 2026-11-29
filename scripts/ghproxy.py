"""本地 CONNECT 代理：用 DoH（阿里 223.5.5.5）解析被阻断的域名，再直连真实 IP。

用途：本机系统 DNS 无法解析 github.com / *.githubusercontent.com，
      而 git / curl 又不支持 --resolve。这里起一个 HTTP CONNECT 代理，
      由它按 SNI 主机名解析并转发，TLS 仍由客户端与真实服务器完成（证书有效）。

  python scripts/ghproxy.py 8899      # 前台
然后：
  git -c http.proxy=http://127.0.0.1:8899 push
  curl -x http://127.0.0.1:8899 https://api.github.com/
"""
import json
import socket
import ssl
import sys
import threading
import urllib.parse

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8899
DOH = ("223.5.5.5", 443)
_cache = {}
_lock = threading.Lock()

# 实测可用的固定映射（DoH 偶尔会返回不稳定的解析结果，这里以真实 GitHub 边缘 IP 为准）
STATIC = {
    "github.com": "20.205.243.166",
    "api.github.com": "20.205.243.168",
    "codeload.github.com": "20.205.243.165",
    "uploads.github.com": "20.205.243.166",
    "objects.githubusercontent.com": "185.199.108.133",
    "raw.githubusercontent.com": "185.199.108.133",
    "gist.githubusercontent.com": "185.199.108.133",
    "wangji330330-ops.github.io": "185.199.108.153",
}


def doh_resolve(host):
    """用阿里 DoH 解析 A 记录；返回 IP 字符串。"""
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE
    import http.client
    conn = http.client.HTTPSConnection(DOH[0], DOH[1], context=ctx, timeout=8)
    try:
        conn.request("GET", f"/resolve?name={urllib.parse.quote(host)}&type=A",
                     headers={"Host": DOH[0], "Accept": "application/json"})
        body = conn.getresponse().read().decode("utf-8", "replace")
        data = json.loads(body)
        ips = [a["data"] for a in data.get("Answer", []) if a.get("type") == 1]
        return ips[0] if ips else None
    finally:
        conn.close()


def resolve(host):
    with _lock:
        if host in _cache:
            return _cache[host]
    if host in STATIC:
        with _lock:
            _cache[host] = STATIC[host]
        return STATIC[host]
    ip = None
    try:
        ip = socket.gethostbyname(host)          # 系统 DNS 能解析就直接用
    except Exception:
        ip = None
    if not ip:
        try:
            ip = doh_resolve(host)
        except Exception as e:
            sys.stderr.write(f"[doh] {host} failed: {e}\n")
    if ip:
        with _lock:
            _cache[host] = ip
        sys.stderr.write(f"[doh] {host} -> {ip}\n")
    return ip


def pipe(a, b):
    """单向搬运，结束只做半关闭（SHUT_WR），让对端有机会发完剩余数据再断。"""
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except Exception:
        pass
    finally:
        try:
            b.shutdown(socket.SHUT_WR)
        except Exception:
            pass


def handle(client):
    upstream = None
    try:
        buf = b""
        while b"\r\n\r\n" not in buf:
            chunk = client.recv(4096)
            if not chunk:
                return
            buf += chunk
            if len(buf) > 65536:
                return
        head = buf.split(b"\r\n\r\n", 1)[0].decode("latin-1")
        lines = head.split("\r\n")
        method, target, _ = (lines[0].split(" ") + ["", "", ""])[:3]

        if method.upper() != "CONNECT":
            client.sendall(b"HTTP/1.1 405 Only CONNECT\r\n\r\n")
            return

        host, _, port = target.partition(":")
        port = int(port or 443)
        ip = resolve(host)
        if not ip:
            client.sendall(b"HTTP/1.1 502 DNS fail\r\n\r\n")
            return

        upstream = socket.create_connection((ip, port), timeout=15)
        client.sendall(b"HTTP/1.1 200 Connection Established\r\n\r\n")
        t = threading.Thread(target=pipe, args=(client, upstream), daemon=True)
        t.start()
        pipe(upstream, client)
        t.join(timeout=60)
    except Exception as e:
        sys.stderr.write(f"[proxy] {e}\n")
    finally:
        for s in (client, upstream):
            try:
                if s:
                    s.close()
            except Exception:
                pass


def main():
    srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    srv.bind(("127.0.0.1", PORT))
    srv.listen(64)
    sys.stderr.write(f"[proxy] listening 127.0.0.1:{PORT}\n")
    sys.stderr.flush()
    while True:
        c, _ = srv.accept()
        threading.Thread(target=handle, args=(c,), daemon=True).start()


if __name__ == "__main__":
    main()