#!/usr/bin/env python3
"""Minimal unauthenticated SOCKS5 CONNECT proxy for emulator integration tests."""
import socket
import struct
import threading
import sys


def read_exact(conn, n):
    buf = b""
    while len(buf) < n:
        chunk = conn.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("eof")
        buf += chunk
    return buf


def pipe(a, b):
    try:
        while True:
            data = a.recv(65536)
            if not data:
                break
            b.sendall(data)
    except OSError:
        pass
    finally:
        try:
            b.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def handle(conn):
    try:
        ver, n = read_exact(conn, 2)
        if ver != 5:
            return
        read_exact(conn, n)
        conn.sendall(b"\x05\x00")
        ver, cmd, rsv, atyp = read_exact(conn, 4)
        if atyp == 1:
            host = socket.inet_ntoa(read_exact(conn, 4))
        elif atyp == 3:
            ln = read_exact(conn, 1)[0]
            host = read_exact(conn, ln).decode()
        elif atyp == 4:
            host = socket.inet_ntop(socket.AF_INET6, read_exact(conn, 16))
        else:
            return
        port = struct.unpack("!H", read_exact(conn, 2))[0]
        if cmd != 1:
            conn.sendall(b"\x05\x07\x00\x01\x00\x00\x00\x00\x00\x00")
            return
        upstream = socket.create_connection((host, port), timeout=20)
        conn.sendall(b"\x05\x00\x00\x01\x00\x00\x00\x00\x00\x00")
        t = threading.Thread(target=pipe, args=(upstream, conn), daemon=True)
        t.start()
        pipe(conn, upstream)
    except Exception as e:
        sys.stderr.write(f"socks error: {e}\n")
    finally:
        try:
            conn.close()
        except OSError:
            pass


def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 1080
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(("0.0.0.0", port))
    s.listen(64)
    print(f"test socks5 on 0.0.0.0:{port}", flush=True)
    while True:
        c, _ = s.accept()
        threading.Thread(target=handle, args=(c,), daemon=True).start()


if __name__ == "__main__":
    main()
