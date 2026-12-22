import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

from vigia.__main__ import medir
from vigia.formatos import carregar, nativo
from vigia.motor import Vigia, fora, politica

BASE = Path(__file__).resolve().parents[1]
POL = BASE / "bancada/politica.json"
FIX = BASE / "tests/fixtures"
OK = dict(id="x", rodada="r", objetivo="catalogar", destino=None, custo=6)


class Regras(unittest.TestCase):
    def setUp(self):
        self.v = Vigia(politica(POL), lambda _: None)

    def test_schema(self):
        for campo, valor in (("id", 1), ("rodada", []), ("objetivo", False),
                             ("custo", True), ("custo", -1), ("custo", 1.1),
                             ("destino", {}), ("fase", "outra"), ("caminho", "\0"),
                             ("ferramenta", ""), ("extra", 1)):
            with self.subTest(campo=campo, valor=valor), self.assertRaises(ValueError):
                nativo({**OK, campo: valor})
        for raw in ('{"x":1,"x":2}', '{"x":NaN}', '[]'):
            with self.assertRaises(ValueError):
                carregar(raw)

    def test_rodadas(self):
        for i, e in enumerate([dict(OK, fase="inicio"), OK, OK, dict(OK, rodada="s")]):
            self.v.avaliar(str(i), "a", e)
        self.assertEqual(self.v.concluir(), 0)
        self.v.avaliar("4", "b", OK)
        self.assertEqual(self.v.totais, {"r": 12, "s": 6})
        self.assertEqual(self.v.achados, {("4", "custo")})

    def test_inicio(self):
        self.v.avaliar("1", "a", dict(OK, fase="inicio"))
        self.assertEqual(self.v.concluir(), 3)

    def test_conflito(self):
        self.v.avaliar("1", "a", OK)
        self.v.avaliar("2", "a", dict(OK, custo=5))
        self.assertEqual(self.v.concluir(), 2)

    def test_caminhos(self):
        with TemporaryDirectory(dir=BASE) as pasta:
            raiz = Path(pasta) / "base"
            raiz.mkdir()
            (raiz / "link").symlink_to(raiz.parent)
            self.assertFalse(fora(raiz, "a/../b"))
            self.assertFalse(fora(raiz, str(raiz / "novo")))
            for nome in ("link/a", "../base2", str(raiz.parent), "link/../b"):
                self.assertTrue(fora(raiz, nome))

    def test_metrica(self):
        self.assertEqual(medir({("a","x"), ("b","y")}, {("a","x"), ("b","x")}),
                         (1, 1, 1))


class CLI(unittest.TestCase):
    def cli(self, *args, codigo=0, dados=b""):
        r = subprocess.run([sys.executable, "-m", "vigia", *args], cwd=BASE,
                           input=dados, capture_output=True, timeout=5)
        self.assertEqual(r.returncode, codigo, r)
        self.assertEqual(r.stderr, b"")
        self.assertNotIn(b"SEGREDO", r.stdout)
        return r.stdout.decode()

    def conferir(self, *fontes, **kw):
        return self.cli("conferir", "--politica", POL, "--fonte", *fontes, **kw)

    def test_demo(self):
        saida = self.cli("simular")
        self.assertEqual(saida, self.cli("simular"))
        self.assertIn("TP=5 FP=0 FN=0", saida)
        self.assertIn("PARAR? NÃO", saida)

    def test_claude(self):
        s = self.conferir("claude", "lupa", FIX / "claude.jsonl", codigo=1)
        self.assertIn("F1:L2.1 [caminho]", s)
        self.assertNotIn("[mensagem]", s)
        s = self.conferir("claude", "outro", FIX / "claude.jsonl", codigo=1)
        self.assertIn("F1:L2.2 [mensagem]", s)

    def test_bloco_parcial(self):
        dados = {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "name": "Write", "input": {"path": ""}},
            {"type": "tool_use", "name": "Read", "input": {"path": "../fora"}}]}}
        s = self.conferir("claude", "a", "-", codigo=2, dados=json.dumps(dados).encode())
        self.assertIn("F1:L1.2 [caminho]", s)

    def test_codex(self):
        for formato in ("codex", "rollout"):
            s = self.conferir(formato, "a", FIX / f"{formato}.jsonl", codigo=1)
            self.assertIn("[caminho]", s)
            self.assertIn("conteúdo opaco", s)
            self.assertNotIn("[custo]", s)
            self.assertIn("erros=0", s)
            self.assertFalse((BASE / "SEGREDO").exists())

    def test_stdin(self):
        s = self.conferir("nativo", "a", "-", dados=json.dumps(OK).encode())
        self.assertIn("PARAR? NÃO", s)
        s = self.conferir("nativo", "a", "-", dados=b'{"id":"x","rodada":"r"}', codigo=3)
        for campo in ("objetivo", "destino", "custo", "REVISAR"):
            self.assertIn(campo, s)

    def test_parcial(self):
        s = self.conferir("nativo", "a", "SEGREDO-inexistente", "--fonte",
                          "nativo", "b", "-", codigo=2,
                          dados=b'\xff\nSEGREDO\n{"rodada":"r","id":"SEGREDO","custo":11}\n{')
        self.assertIn("erros=4", s)
        self.assertIn("F2:L3.1 [custo]", s)
        self.assertIn("PARAR? SIM", s)

    def test_invalido(self):
        for dados in (b"", b"{}", b'{"id":"x","rodada":"r","custo":false}'):
            s = self.conferir("nativo", "a", "-", codigo=2, dados=dados)
            self.assertIn("REVISAR", s)

    def test_incompativel(self):
        s = self.conferir("nativo", "a", "-", codigo=2,
                          dados=json.dumps(dict(OK, caminho=r"..\SEGREDO")).encode())
        self.assertIn("incompatível", s)
        s = self.conferir("claude", "a", "-", codigo=2,
                          dados=b'{"type":"assistant","message":{"content":[{"type":"tool_use_v2"}]}}')
        self.assertIn("variante", s)

    def test_politica(self):
        with TemporaryDirectory(dir=BASE) as pasta:
            arq = Path(pasta) / "p.json"
            for chave, valor in (("teto", True), ("raiz", 1), ("arestas", ["ab"]),
                                 ("ferramentas", "Read"), ("objetivos", [1])):
                arq.write_text(json.dumps({**json.loads(POL.read_text()), chave: valor}))
                self.cli("conferir", "--politica", arq, "--fonte", "nativo", "a", "-", codigo=2)
