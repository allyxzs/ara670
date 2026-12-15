import json
import sys
import threading
import unittest
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from monitor_mencoes import core
from monitor_mencoes.cli import main
from monitor_mencoes.server import criar_servidor


class TestSentimento(unittest.TestCase):
    def test_lexico(self):
        self.assertEqual(core.sentimento("excelente, recomendo!")[0], "positivo")
        self.assertEqual(core.sentimento("péssimo, que vergonha")[0], "negativo")
        self.assertEqual(core.sentimento("abriu às nove horas")[0], "neutro")

    def test_acento_e_caixa(self):
        self.assertEqual(core.sentimento("ÓTIMO")[0], "positivo")
        self.assertEqual(core.sem_acento("Menções"), "mencoes")


class TestAnalisar(unittest.TestCase):
    def test_demo(self):
        r = core.demo()
        self.assertEqual(r["total"], 12)
        self.assertEqual(sum(r["sentimento"].values()), 12)
        self.assertEqual(r["periodo"], {"de": "2026-12-10", "ate": "2026-12-14"})

    def test_pico_detectado(self):
        r = core.demo()
        self.assertEqual([p["data"] for p in r["picos"]], ["2026-12-12"])
        self.assertTrue(any(a["tipo"] == "pico" for a in r["alertas"]))

    def test_alerta_negativo_grande_alcance(self):
        r = core.demo()
        grandes = [a for a in r["alertas"]
                   if a["tipo"] == "negativo de grande alcance"]
        self.assertTrue(grandes)
        self.assertTrue(all(a["alcance"] >= 1000 for a in grandes))

    def test_por_fonte_e_termos(self):
        r = core.demo()
        fontes = {f["fonte"]: f["total"] for f in r["por_fonte"]}
        self.assertEqual(fontes["rede social"], 7)
        termos = {t["termo"] for t in r["termos_associados"]}
        self.assertIn("atendimento", termos)
        self.assertNotIn("serra", termos)  # nome da marca fora dos termos

    def test_deterministico_e_grafico(self):
        self.assertEqual(core.demo(), core.demo())
        self.assertEqual(core.grafico_svg(), core.grafico_svg())
        self.assertIn("Monitor de Menções", core.grafico_svg())

    def test_validacao(self):
        for entrada in (
            {"mencoes": []},
            {"mencoes": [{"fonte": "", "data": "2026-12-01", "texto": "x"}]},
            {"mencoes": [{"fonte": "f", "data": "01/12/2026", "texto": "x"}]},
            {"mencoes": [{"fonte": "f", "data": "2026-12-01", "texto": "x",
                          "alcance": -5}]},
        ):
            with self.assertRaises(core.ErroMonitor):
                core.analisar(entrada)

    def test_lista_pura_aceita(self):
        r = core.analisar([{"fonte": "fórum", "data": "2026-12-01",
                            "texto": "ótimo produto"}])
        self.assertEqual(r["sentimento"]["positivo"], 1)


class TestServidor(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.servidor = criar_servidor(porta=0)
        cls.porta = cls.servidor.server_address[1]
        cls.thread = threading.Thread(target=cls.servidor.serve_forever,
                                      daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.servidor.shutdown()

    def _get(self, caminho):
        with urllib.request.urlopen(
                f"http://127.0.0.1:{self.porta}{caminho}") as r:
            return r.status, r.read().decode("utf-8")

    def test_health_e_demo(self):
        status, corpo = self._get("/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(corpo),
                         {"ok": True, "agente": "ara670", "porta": 6700})
        status, corpo = self._get("/api/demo")
        self.assertEqual(json.loads(corpo)["total"], 12)

    def test_pagina_e_404(self):
        status, corpo = self._get("/")
        self.assertEqual(status, 200)
        self.assertIn("Monitor de Menções", corpo)
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            self._get("/nada")
        self.assertEqual(ctx.exception.code, 404)

    def test_post_analisar(self):
        dados = json.dumps({"marca": "X", "mencoes": [
            {"fonte": "fórum", "data": "2026-12-01", "texto": "X é excelente",
             "alcance": 10}]}).encode("utf-8")
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar", data=dados,
            headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req) as r:
            self.assertEqual(json.loads(r.read())["sentimento"]["positivo"], 1)

    def test_post_invalido(self):
        req = urllib.request.Request(
            f"http://127.0.0.1:{self.porta}/api/analisar",
            data=b"{quebrado", method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req)
        self.assertEqual(ctx.exception.code, 400)


class TestCli(unittest.TestCase):
    def test_versao_e_demo(self):
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["grafico"]), 0)

    def test_comando_desconhecido(self):
        self.assertEqual(main(["voar"]), 1)


if __name__ == "__main__":
    unittest.main()
