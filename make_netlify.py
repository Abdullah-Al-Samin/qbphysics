"""Build the password-protected Netlify copy of the site into /home/claude/hscmath.

The chapter list (embedded in index.html) and every data/chN.json are encrypted with
AES-256-GCM. The key comes from the password via PBKDF2-SHA256, so nothing readable is
served without the password. The page asks for the password, derives the key in the
browser (Web Crypto) and decrypts everything there.
"""
import base64, json, os, re, shutil, sys
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

SRC = '/home/claude/solution2'
DST = '/home/claude/hscmath'
PASSWORD = os.environ['SITE_PASSWORD']
ITER = 250000

b64 = lambda b: base64.b64encode(b).decode()
salt = os.urandom(16)
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(PASSWORD.encode())
aes = AESGCM(key)

def enc(text):
    iv = os.urandom(12)
    return {'iv': b64(iv), 'ct': b64(aes.encrypt(iv, text.encode('utf-8'), None))}

html = open(f'{SRC}/index.html', encoding='utf-8').read()
m = re.search(r'<script id="data" type="application/json">(.*?)</script>', html, re.S)
meta = m.group(1).replace('<\\/', '</')
html = html.replace(m.group(0), '<script id="data" type="application/json"></script>')
# main app script must wait for the unlock: turn it into inert text
i = html.rindex('<script>')
html = html[:i] + '<script type="text/plain" id="app">' + html[i + len('<script>'):]

gate_cfg = json.dumps({'salt': b64(salt), 'iter': ITER, 'meta': enc(meta)})
gate = open('/home/claude/gate.html', encoding='utf-8').read().replace('__GATE__', gate_cfg)
html = html.replace('</body>', gate + '\n</body>')
html = html.replace('<meta name="viewport"', '<meta name="robots" content="noindex"><meta name="viewport"', 1)
open(f'{DST}/index.html', 'w', encoding='utf-8').write(html)

os.makedirs(f'{DST}/data', exist_ok=True)
for f in sorted(os.listdir(f'{SRC}/data')):
    if f.endswith('.json'):
        txt = open(f'{SRC}/data/{f}', encoding='utf-8').read()
        json.dump(enc(txt), open(f'{DST}/data/{f}', 'w'))
print('ok', len(os.listdir(f'{DST}/data')), 'data files')
