import json
import struct

HEADER = struct.Struct("!I")

def send_msg(sock, obj, payload: bytes = b""):
    head = json.dumps(obj).encode()
    sock.sendall(HEADER.pack(len(head)) + head)
    if payload:
        sock.sendall(HEADER.pack(len(payload)) + payload)

def recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("peer closed")
        buf += chunk
    return buf

def recv_msg(sock):
    (hlen,) = HEADER.unpack(recv_exact(sock, HEADER.size))
    head = json.loads(recv_exact(sock, hlen).decode())
    payload = b""
    if head.get("has_payload"):
        (plen,) = HEADER.unpack(recv_exact(sock, HEADER.size))
        payload = recv_exact(sock, plen)
    return head, payload