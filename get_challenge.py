#!/usr/bin/env python3
import socket, ssl, re

s = socket.socket()
s.settimeout(10)
s.connect(("onebitaway.challsa.nitectf.com", 1337))
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE
ss = ctx.wrap_socket(s, server_hostname="onebitaway.challsa.nitectf.com")

data = b""
while True:
    try:
        chunk = ss.recv(8192)
        if not chunk:
            break
        data += chunk
        if b"s0 = " in data:
            break
    except:
        break

resp = data.decode(errors='replace')

# Parse the values
n_match = re.search(r'n = (\d+)', resp)
a_match = re.search(r'a = (\d+)', resp)
b_match = re.search(r'b = (\d+)', resp)
p_match = re.search(r'p = (\d+)', resp)
hs_match = re.search(r'hs = \[(.*?)\]', resp, re.DOTALL)

if all([n_match, a_match, b_match, p_match, hs_match]):
    n = int(n_match.group(1))
    a = int(a_match.group(1))
    b = int(b_match.group(1))
    p = int(p_match.group(1))
    hs = [int(x.strip()) for x in hs_match.group(1).split(',')]
    print(f"n={n}, a={a}, b={b}, p={p}, hs_len={len(hs)}")
    print(f"hs={hs}")
else:
    print("FAILED to parse")

ss.close()