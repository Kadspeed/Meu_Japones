# Coloque este arquivo junto de hiragana.html, celular.html, palavras.js, katakana.js e kanji.js e rode: python servidor.py
import io, json, socket, webbrowser
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path

try:
    import qrcode
    import qrcode.image.svg
except ImportError:
    raise SystemExit("Falta a biblioteca do QR code. Rode: pip install qrcode")

PASTA = Path(__file__).parent
PORTA = 8000
estado = {"id": ""}
resposta = {"seq": 0, "id": "", "txt": ""}

# script injetado na página do PC (o hiragana.html não precisa ser editado)
PONTE = """<script>
(()=>{
let visto=null,sessao=Date.now();
setInterval(async()=>{
  const id=(aula&&cur&&!done)?sessao+":"+total+":"+n+":"+cur.japones:"";
  const body=id?{id,pt:cur.portugues,ro:cur.romaji,kana:cur.japones}:{id:""};
  try{
    const r=await(await fetch("/estado",{method:"POST",body:JSON.stringify(body)})).json();
    if(visto===null){visto=r.seq;return;}
    if(r.seq!==visto){
      visto=r.seq;
      if(id&&r.id===id&&!done){
        $("ans").value=r.txt;check();
        if(done)setTimeout(()=>{if(done)next();},1500);
      }
    }
  }catch(e){}
},600);
})();
</script></body>"""

class H(BaseHTTPRequestHandler):
    def envia(self, dados, tipo="application/json"):
        self.send_response(200)
        self.send_header("Content-Type", tipo + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(dados.encode("utf-8"))

    def do_GET(self):
        if self.path == "/":
            html = (PASTA / "hiragana.html").read_text(encoding="utf-8")
            self.envia(html.replace("</body>", PONTE), "text/html")
        elif self.path in ("/palavras.js", "/katakana.js", "/kanji.js"):
            self.envia((PASTA / self.path[1:]).read_text(encoding="utf-8"), "application/javascript")
        elif self.path == "/c":
            self.envia((PASTA / "celular.html").read_text(encoding="utf-8"), "text/html")
        elif self.path.startswith("/qr.svg"):
            buf = io.BytesIO()
            qrcode.make(URL, image_factory=qrcode.image.svg.SvgPathImage).save(buf)
            self.envia(buf.getvalue().decode("utf-8"), "image/svg+xml")
        elif self.path == "/ip":
            self.envia(json.dumps({"url": URL}))
        elif self.path == "/estado":
            self.envia(json.dumps(estado))
        else:
            self.send_error(404)

    def do_POST(self):
        global estado
        d = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self.path == "/estado":
            estado = d
        elif self.path == "/resposta":
            resposta.update(seq=resposta["seq"] + 1, id=d["id"], txt=d["txt"])
        self.envia(json.dumps(resposta))

    def log_message(self, *a):
        pass

s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
try:
    s.connect(("8.8.8.8", 80)); ip = s.getsockname()[0]
except OSError:
    ip = "IP-DO-PC"
s.close()
print(f"No PC:      http://localhost:{PORTA}")
URL = f"http://{ip}:{PORTA}/c"
print(f"No celular: {URL}")
servidor = ThreadingHTTPServer(("0.0.0.0", PORTA), H)
webbrowser.open(f"http://localhost:{PORTA}")  # abre o site sozinho
servidor.serve_forever()