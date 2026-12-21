"""Gera o index.html com login por matrícula + senha e dados separados por perfil.

Cada perfil (escopo) tem seus dados criptografados com uma chave própria (AES-256-GCM, dados comprimidos com gzip).
Cada usuário recebe a chave do seu escopo embrulhada com a senha dele (PBKDF2-SHA256, 300 mil iterações).
Quem não tem a senha de um escopo não consegue abrir aqueles dados, mesmo lendo o código da página.

Uso: python3 gerar_acessos.py painel_completo.html acessos.json senhas.json saida.html
  acessos.json: {"usuarios": [{"id": "99821090", "nome": "...", "perfil": "Gerente", "lideres": ["*"] ou ["NOME DO LIDER", ...]}]}
  senhas.json:  {"99821090": "senha", ...}   (NUNCA vai para o repositório)
"""
import sys, os, re, json, gzip, base64, hashlib, unicodedata
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

src, acessos, senhas, dst = sys.argv[1:5]
IT = 300000
N = lambda s: unicodedata.normalize('NFD', re.sub(r'\s+', ' ', str(s or '')).strip().upper()).encode('ascii', 'ignore').decode()
b64 = lambda x: base64.b64encode(x).decode()
html = open(src, encoding='utf-8').read()
scripts = list(re.finditer(r'<script>([\s\S]*?)</script>', html))
raw_m = [m for m in scripts if m.group(1).lstrip().startswith('const RAW = ')][0]
app_m = scripts[scripts.index(raw_m) + 1]
RAW = json.loads(raw_m.group(1).strip()[len('const RAW = '):].rstrip(';').strip())
APP = app_m.group(1)
U = json.load(open(acessos, encoding='utf-8'))['usuarios']; S = json.load(open(senhas, encoding='utf-8'))

def recorte(lideres):
    if '*' in lideres: return RAW
    L = {N(x) for x in lideres}
    m = [r for r in RAW['m'] if N(r[2]) in L]
    ids = {str(r[0]) for r in m}; nomes = {N(r[1]) for r in m}
    return {'m': m, 'n': [r for r in RAW['n'] if str(r[0]) in ids], 'c': [r for r in RAW['c'] if N(r[0]) in nomes]}

escopos, chaves, blobs, users = {}, {}, {}, {}
for u in U:
    k = '*' if '*' in u['lideres'] else '|'.join(sorted(N(x) for x in u['lideres']))
    if k not in chaves:
        chaves[k] = AESGCM.generate_key(256); iv = os.urandom(12)
        dados = gzip.compress(json.dumps(recorte(u['lideres']), ensure_ascii=False).encode())
        blobs[str(len(blobs))] = {'i': b64(iv), 'c': b64(AESGCM(chaves[k]).encrypt(iv, dados, None))}
        escopos[k] = str(len(blobs) - 1)
    salt, iv = os.urandom(16), os.urandom(12)
    kek = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=IT).derive(S[u['id']].encode())
    users[hashlib.sha256(('cj:' + u['id']).encode()).hexdigest()] = {
        's': b64(salt), 'i': b64(iv), 'w': b64(AESGCM(kek).encrypt(iv, chaves[k], None)), 'b': escopos[k], 'n': u['nome'], 'p': u['perfil']}

loader = '''<style>#cjLogin{position:fixed;inset:0;z-index:9999;display:grid;place-items:center;background:#f5f4f0;font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#17171a}
#cjLogin form{background:#fff;border:1px solid #e4e2dc;border-radius:14px;padding:28px 26px;width:min(340px,88vw);box-shadow:0 6px 24px rgba(0,0,0,.06)}
#cjLogin h1{font-size:18px;margin:0 0 4px}#cjLogin p{margin:0 0 16px;color:#6b6a64;font-size:13px}
#cjLogin input[type=text],#cjLogin input[type=password]{width:100%;box-sizing:border-box;padding:11px 12px;border:1px solid #d6d3cc;border-radius:9px;font-size:15px;margin-bottom:10px}
#cjLogin button{width:100%;margin-top:4px;padding:11px;border:0;border-radius:9px;background:#17171a;color:#fff;font-size:15px;cursor:pointer}
#cjLogin label{display:flex;gap:8px;align-items:center;margin-top:10px;font-size:13px;color:#6b6a64}#cjErr{color:#b42318;font-size:13px;min-height:18px;margin-top:10px}
#cjUser{position:fixed;right:10px;bottom:10px;z-index:9998;background:#17171a;color:#fff;border-radius:999px;padding:6px 12px;font:12px system-ui,sans-serif;display:none;gap:10px;align-items:center;opacity:.85}
#cjUser a{color:#fff;text-decoration:underline;cursor:pointer}</style>
<div id="cjLogin"><form id="cjF"><h1>Controle de Jornada</h1><p>Packaging · acesso restrito. Entre com a sua matrícula e senha.</p>
<input type="text" id="cjId" inputmode="numeric" autocomplete="username" placeholder="Matrícula (ID)">
<input type="password" id="cjPw" autocomplete="current-password" placeholder="Senha">
<button id="cjB">Entrar</button><label><input type="checkbox" id="cjL"> Lembrar neste aparelho</label><div id="cjErr"></div></form></div>
<div id="cjUser"><span id="cjNome"></span><a id="cjSair">Sair</a></div>
<script>
const CJ_U = __USERS__, CJ_B = __BLOBS__, CJ_IT = __IT__, CJ_APP = __APP__;
(function(){
const d = s => Uint8Array.from(atob(s), c => c.charCodeAt(0));
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, "0")).join("");
async function entrar(id, pw, lembrar){
  id = String(id).replace(/\\D/g, "");
  const u = CJ_U[hex(await crypto.subtle.digest("SHA-256", new TextEncoder().encode("cj:" + id)))];
  if (!u) throw 0;
  const k0 = await crypto.subtle.importKey("raw", new TextEncoder().encode(pw), "PBKDF2", false, ["deriveKey"]);
  const kek = await crypto.subtle.deriveKey({ name: "PBKDF2", salt: d(u.s), iterations: CJ_IT, hash: "SHA-256" }, k0, { name: "AES-GCM", length: 256 }, false, ["decrypt"]);
  const kraw = await crypto.subtle.decrypt({ name: "AES-GCM", iv: d(u.i) }, kek, d(u.w));
  const k = await crypto.subtle.importKey("raw", kraw, "AES-GCM", false, ["decrypt"]);
  const b = CJ_B[u.b], gz = await crypto.subtle.decrypt({ name: "AES-GCM", iv: d(b.i) }, k, d(b.c));
  const txt = await new Response(new Blob([gz]).stream().pipeThrough(new DecompressionStream("gzip"))).text();
  window.RAW = JSON.parse(txt);
  try { if (lembrar) localStorage.setItem("cj_login", JSON.stringify([id, pw])); } catch(e) {}
  document.getElementById("cjLogin").remove();
  document.getElementById("cjNome").textContent = u.n + " · " + u.p;
  document.getElementById("cjUser").style.display = "flex";
  const s = document.createElement("script"); s.textContent = CJ_APP; document.body.appendChild(s);
}
document.getElementById("cjSair").onclick = () => { try { localStorage.removeItem("cj_login"); } catch(e) {} location.reload(); };
const f = document.getElementById("cjF"), e = document.getElementById("cjErr"), bt = document.getElementById("cjB");
f.onsubmit = async ev => { ev.preventDefault(); e.textContent = ""; bt.disabled = true; bt.textContent = "Abrindo…";
  try { await entrar(document.getElementById("cjId").value, document.getElementById("cjPw").value, document.getElementById("cjL").checked); }
  catch(x) { e.textContent = "Matrícula ou senha incorreta."; bt.disabled = false; bt.textContent = "Entrar"; } };
try { const s = JSON.parse(localStorage.getItem("cj_login") || "null"); if (s) { bt.disabled = true; bt.textContent = "Abrindo…";
  entrar(s[0], s[1], true).catch(() => { localStorage.removeItem("cj_login"); bt.disabled = false; bt.textContent = "Entrar"; }); } } catch(e) {}
})();
</script>'''
loader = (loader.replace('__USERS__', json.dumps(users)).replace('__BLOBS__', json.dumps(blobs))
          .replace('__IT__', str(IT)).replace('__APP__', json.dumps(APP).replace('</', '<\\/')))
out = html[:raw_m.start()] + loader + html[app_m.end():]
out = out.replace('<head>', '<head><meta name="robots" content="noindex,nofollow">', 1)
open(dst, 'w', encoding='utf-8').write(out)
print(f"ok · {len(users)} usuários · {len(blobs)} pacotes · {len(out)//1024} KB")
