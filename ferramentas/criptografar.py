"""Gera o index.html protegido por senha (AES-256-GCM, chave PBKDF2-SHA256 600 mil iterações).
Uso: python3 encrypt.py SENHA entrada.html saida.html"""
import sys, os, base64, json
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
senha, src, dst = sys.argv[1], sys.argv[2], sys.argv[3]
salt, iv, IT = os.urandom(16), os.urandom(12), 600000
key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=IT).derive(senha.encode())
ct = AESGCM(key).encrypt(iv, open(src, 'rb').read(), None)
b = lambda x: base64.b64encode(x).decode()
P = json.dumps({'s': b(salt), 'i': b(iv), 'n': IT, 'c': b(ct)})
html = '''<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow"><title>Controle de Jornada · Packaging</title>
<style>body{margin:0;min-height:100vh;display:grid;place-items:center;background:#f5f4f0;font:15px/1.4 system-ui,-apple-system,Segoe UI,Roboto,sans-serif;color:#17171a}
.c{background:#fff;border:1px solid #e4e2dc;border-radius:14px;padding:28px 26px;width:min(340px,88vw);box-shadow:0 6px 24px rgba(0,0,0,.06)}
h1{font-size:18px;margin:0 0 4px}p{margin:0 0 18px;color:#6b6a64;font-size:13px}
input[type=password]{width:100%;box-sizing:border-box;padding:11px 12px;border:1px solid #d6d3cc;border-radius:9px;font-size:15px}
button{width:100%;margin-top:12px;padding:11px;border:0;border-radius:9px;background:#17171a;color:#fff;font-size:15px;cursor:pointer}
label{display:flex;gap:8px;align-items:center;margin-top:12px;font-size:13px;color:#6b6a64}.e{color:#b42318;font-size:13px;min-height:18px;margin-top:10px}</style></head>
<body><form class="c" id="f"><h1>Controle de Jornada</h1><p>Packaging · acesso restrito. Digite a senha.</p>
<input type="password" id="s" autocomplete="current-password" placeholder="Senha" autofocus>
<label><input type="checkbox" id="l"> Lembrar neste aparelho</label>
<button id="b">Entrar</button><div class="e" id="e"></div></form>
<script>
const P=__P__;
const d=s=>Uint8Array.from(atob(s),c=>c.charCodeAt(0));
async function abrir(senha,lembrar){
  const k0=await crypto.subtle.importKey("raw",new TextEncoder().encode(senha),"PBKDF2",false,["deriveKey"]);
  const k=await crypto.subtle.deriveKey({name:"PBKDF2",salt:d(P.s),iterations:P.n,hash:"SHA-256"},k0,{name:"AES-GCM",length:256},false,["decrypt"]);
  const html=new TextDecoder().decode(await crypto.subtle.decrypt({name:"AES-GCM",iv:d(P.i)},k,d(P.c)));
  try{ if(lembrar) localStorage.setItem("cj_senha",senha); }catch(e){}
  document.open(); document.write(html); document.close();
}
const f=document.getElementById("f"),e=document.getElementById("e"),b=document.getElementById("b");
f.onsubmit=async ev=>{ev.preventDefault();e.textContent="";b.disabled=true;b.textContent="Abrindo…";
  try{await abrir(document.getElementById("s").value,document.getElementById("l").checked);}
  catch(x){e.textContent="Senha incorreta.";b.disabled=false;b.textContent="Entrar";try{localStorage.removeItem("cj_senha")}catch(_){}}};
try{const s=localStorage.getItem("cj_senha"); if(s){b.disabled=true;b.textContent="Abrindo…";abrir(s,true).catch(()=>{localStorage.removeItem("cj_senha");b.disabled=false;b.textContent="Entrar";});}}catch(_){}
</script></body></html>'''.replace('__P__', P)
open(dst, 'w', encoding='utf-8').write(html)
print('ok', len(html))
