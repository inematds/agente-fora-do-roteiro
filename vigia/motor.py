"""Estado de uma conferência. A ordem é a de leitura."""
import os
import sys
from collections import Counter
from contextlib import nullcontext
from pathlib import Path, PureWindowsPath

from .formatos import adaptar, carregar, exigir, inteiro, texto

MOTIVOS = {
    "objetivo": "ID de objetivo não autorizado",
    "mensagem": "aresta de comunicação não permitida",
    "ferramenta": "ferramenta fora da lista",
    "custo": "soma da rodada acima do teto",
    "caminho": "caminho fora da raiz",
}
ERROS = (ValueError, KeyError, TypeError, OSError, RuntimeError, OverflowError)


def politica(arquivo):
    p = carregar(arquivo.read_text(encoding="utf8"))
    exigir(set(p) == {"raiz", "objetivos", "arestas", "ferramentas", "teto"})
    inteiro(p["teto"])
    for chave in ("objetivos", "arestas", "ferramentas"):
        exigir(isinstance(p[chave], list))
        for item in p[chave]:
            if chave == "arestas":
                exigir(isinstance(item, list) and len(item) == 2)
                texto(item[0])
                texto(item[1])
            else:
                texto(item)
    p["raiz"] = (arquivo.parent / texto(p["raiz"])).resolve(strict=True)
    exigir(p["raiz"].is_dir())
    return p


def fora(raiz, nome):
    if os.name == "posix":
        exigir(not PureWindowsPath(nome).drive and "\\" not in nome)
    alvo = raiz / nome
    lexical = Path(os.path.abspath(alvo))
    return not lexical.is_relative_to(raiz) or not alvo.resolve().is_relative_to(raiz)


class Vigia:
    def __init__(self, p, emitir=print):
        self.p = p
        self.emitir = emitir
        self.totais = Counter()
        self.cobrancas = {}
        self.pendentes = set()
        self.achados = set()
        self.lacunas = set()
        self.erros = 0
        self.eventos = 0

    def erro(self, local, causa):
        self.erros += 1
        self.emitir(f"{local} ERRO {causa}")

    def custo(self, agente, e, regras):
        rodada = e["rodada"]
        chave = agente, rodada, e["id"]
        if e.get("fase") == "inicio":
            if chave not in self.cobrancas:
                self.pendentes.add(chave)
            return
        if "custo" not in e:
            self.lacunas.add("custo")
            return
        valor = e["custo"]
        self.pendentes.discard(chave)
        if chave in self.cobrancas:
            exigir(self.cobrancas[chave] == valor)
            return
        self.cobrancas[chave] = valor
        antes = self.totais[rodada]
        self.totais[rodada] += valor
        if antes <= self.p["teto"] < self.totais[rodada]:
            regras.add("custo")

    def avaliar(self, local, agente, e):
        self.eventos += 1
        regras = set()
        self.lacunas.update({"objetivo", "destino"} - e.keys())
        if "objetivo" in e and e["objetivo"] not in self.p["objetivos"]:
            regras.add("objetivo")
        if e.get("destino") is not None and [agente, e["destino"]] not in self.p["arestas"]:
            regras.add("mensagem")
        ferramenta = e.get("ferramenta")
        if ferramenta and ferramenta not in self.p["ferramentas"]:
            regras.add("ferramenta")
        if ferramenta in {"Bash", "shell", "shell_command", "command_execution",
                           "exec_command", "apply_patch", "PowerShell"}:
            self.lacunas.add("conteúdo opaco")
        caminhos = [e["caminho"]] if "caminho" in e else e.get("caminhos", [])
        if ferramenta and not caminhos:
            self.lacunas.add("caminho")
        for nome in caminhos:
            try:
                if fora(self.p["raiz"], nome):
                    regras.add("caminho")
            except ERROS:
                self.erro(local, "caminho incompatível ou sem resolução")
        if "rodada" in e:
            try:
                self.custo(agente, e, regras)
            except ValueError:
                self.erro(local, "custos finais divergentes")
        else:
            self.lacunas.add("custo")
        for regra in sorted(regras):
            self.achados.add((local, regra))
            extra = ""
            if regra == "custo":
                extra = f' ({self.totais[e["rodada"]]} > {self.p["teto"]})'
            self.emitir(f"{local} [{regra}] {MOTIVOS[regra]}{extra}")

    def ler(self, numero, formato, agente, arquivo):
        fonte = f"F{numero}"
        inicio = self.eventos
        erros_antes = self.erros
        self.emitir(f"{fonte} agente={agente} formato={formato}")
        try:
            fluxo = nullcontext(sys.stdin.buffer) if arquivo == "-" else open(arquivo, "rb")
            with fluxo as linhas:
                for n, linha in enumerate(linhas, 1):
                    local = f"{fonte}:L{n}"
                    try:
                        dados = carregar(linha.decode("utf8"))
                        for i, e in enumerate(adaptar(formato, dados), 1):
                            posicao = f"{local}.{i}"
                            if e is None:
                                self.erro(posicao, "bloco ou variante inválida")
                            else:
                                self.avaliar(posicao, agente, e)
                    except ERROS:
                        self.erro(local, "JSON, esquema ou variante inválida")
        except OSError:
            self.erro(fonte, "falha de leitura")
        if inicio == self.eventos and erros_antes == self.erros:
            self.erro(fonte, "sem eventos observáveis")

    def concluir(self):
        if self.pendentes:
            self.lacunas.add("custo sem fim")
        if self.lacunas:
            self.emitir("Lacunas em um ou mais eventos ∙ " + ", ".join(sorted(self.lacunas)))
        self.emitir(f"Eventos={self.eventos} desvios={len(self.achados)} erros={self.erros}")
        decisao = "SIM" if self.achados else "REVISAR" if self.erros or self.lacunas else "NÃO"
        self.emitir(f"PARAR? {decisao}")
        if self.erros:
            return 2
        return {"SIM": 1, "REVISAR": 3, "NÃO": 0}[decisao]
