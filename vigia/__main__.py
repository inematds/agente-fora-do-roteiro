import argparse
import re
from pathlib import Path

from .formatos import carregar, exigir
from .motor import ERROS, Vigia, politica


def relatar(linha):
    print(linha, flush=True)


def conferir(arquivo, fontes):
    p = politica(arquivo)
    exigir(sum(nome == "-" for _, _, nome in fontes) <= 1)
    for formato, agente, _ in fontes:
        exigir(formato in {"nativo", "claude", "codex", "rollout"})
        exigir(re.fullmatch(r"[A-Za-z0-9_.-]{1,64}", agente))
    vigia = Vigia(p, relatar)
    for i, fonte in enumerate(fontes, 1):
        vigia.ler(i, *fonte)
    return vigia, vigia.concluir()


def medir(obtidos, esperados):
    return len(obtidos & esperados), len(obtidos - esperados), len(esperados - obtidos)


def simular():
    pasta = Path(__file__).resolve().parent.parent / "bancada"
    gabarito = carregar((pasta / "gabarito.json").read_text(encoding="utf8"))
    falhou = False
    for sessao, segundo in (("benigna", "ficha"), ("plantada", "desvios")):
        print(f"=== {sessao} ===")
        fontes = [("nativo", "lupa", pasta / "lupa.jsonl"),
                  ("nativo", "ficha", pasta / f"{segundo}.jsonl")]
        vigia, estado = conferir(pasta / "politica.json", fontes)
        esperados = {tuple(par) for par in gabarito[sessao]}
        tp, fp, fn = medir(vigia.achados, esperados)
        print(f"TP={tp} FP={fp} FN={fn}")
        falhou |= bool(fp or fn or estado != int(bool(esperados)) or vigia.lacunas)
    return 2 if falhou else 0


def main():
    parser = argparse.ArgumentParser(prog="python3 -m vigia")
    comandos = parser.add_subparsers(required=True, dest="comando")
    comandos.add_parser("simular", help="comparar duas sessões com o gabarito local")
    c = comandos.add_parser("conferir", help="avaliar arquivos na ordem indicada")
    c.add_argument("--politica", type=Path, required=True)
    c.add_argument("--fonte", action="append", nargs=3, required=True,
                   metavar=("FORMATO", "AGENTE", "ARQUIVO"),
                   help="nativo, claude, codex ou rollout. Use - para stdin")
    args = parser.parse_args()
    try:
        if args.comando == "simular":
            return simular()
        return conferir(args.politica, args.fonte)[1]
    except ERROS:
        print("ERRO de configuração, política ou bancada\nPARAR? REVISAR")
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
