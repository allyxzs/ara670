"""Servidor local do ARA 670 — só 127.0.0.1:6700."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import core
from .web import PAGINA


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def do_GET(self):
            if self.path == "/":
                self._enviar(200, PAGINA, "text/html; charset=utf-8")
            elif self.path == "/api/health":
                self._enviar(200, json.dumps(
                    {"ok": True, "agente": "ara670", "porta": core.PORTA},
                    ensure_ascii=False))
            elif self.path == "/api/demo":
                self._enviar(200, json.dumps(core.demo(), ensure_ascii=False))
            else:
                self._enviar(404, json.dumps({"erro": "rota não encontrada"},
                                             ensure_ascii=False))

        def do_POST(self):
            if self.path != "/api/analisar":
                self._enviar(404, json.dumps({"erro": "rota não encontrada"},
                                             ensure_ascii=False))
                return
            try:
                tamanho = int(self.headers.get("Content-Length", 0))
                if tamanho > 2_000_000:
                    raise core.ErroMonitor("corpo grande demais")
                entrada = json.loads(self.rfile.read(tamanho).decode("utf-8"))
                resultado = core.analisar(entrada)
            except (ValueError, core.ErroMonitor) as e:
                self._enviar(400, json.dumps({"erro": str(e)}, ensure_ascii=False))
                return
            self._enviar(200, json.dumps(resultado, ensure_ascii=False))

    return Handler


def criar_servidor(porta=core.PORTA):
    return ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())


def servir(porta=core.PORTA):
    servidor = criar_servidor(porta)
    print(f"ARA 670 · Monitor de Menções — TV ligada em "
          f"http://127.0.0.1:{porta} (só local)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
