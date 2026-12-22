"""Reduz cada linha a campos observáveis. Nenhum argumento vira comando."""
import json


def exigir(condicao):
    if not condicao:
        raise ValueError()


def texto(valor):
    exigir(isinstance(valor, str) and valor.strip() and "\0" not in valor)
    valor.encode("utf8")
    return valor


def inteiro(valor):
    exigir(type(valor) is int and 0 <= valor < 2**63)
    return valor


def objeto(valor):
    exigir(isinstance(valor, dict))
    return valor


def unico(pares):
    dados = dict(pares)
    exigir(len(dados) == len(pares))
    return dados


def carregar(raw):
    return objeto(json.loads(raw, object_pairs_hook=unico,
                             parse_constant=lambda _: exigir(False)))


def nativo(d):
    exigidos = {"id", "rodada"}
    opcionais = {"objetivo", "destino", "ferramenta", "caminho", "custo", "fase"}
    exigir(exigidos <= d.keys() <= exigidos | opcionais)
    for chave in d.keys() - {"custo", "destino"}:
        texto(d[chave])
    if "custo" in d:
        inteiro(d["custo"])
    if "destino" in d and d["destino"] is not None:
        texto(d["destino"])
    exigir(d.get("fase", "fim") in ("inicio", "fim"))
    return d


def chamada(nome, args):
    evento = {"ferramenta": texto(nome)}
    objeto(args)
    for chave in ("file_path", "path", "notebook_path", "cwd", "workdir"):
        if chave in args and args[chave] is not None:
            evento.setdefault("caminhos", []).append(texto(args[chave]))
    if nome == "SendMessage" and "recipient" in args:
        evento["destino"] = texto(args["recipient"])
    return evento


def adaptar(formato, d):
    if formato == "nativo":
        yield nativo(d)
        return
    tipo = texto(d["type"])
    if formato == "claude":
        if tipo == "assistant":
            blocos = objeto(d["message"])["content"]
            exigir(isinstance(blocos, list))
            for bloco in blocos:
                try:
                    uso = texto(objeto(bloco)["type"])
                    if uso == "tool_use":
                        yield chamada(bloco["name"], bloco["input"])
                    elif uso not in {"text", "thinking", "redacted_thinking"}:
                        raise ValueError()
                except (KeyError, ValueError, TypeError):
                    # Preserva as chamadas seguintes da mesma linha.
                    yield None
        elif tipo not in {"user", "system", "progress", "summary", "file-history-snapshot"}:
            raise ValueError()
    elif formato == "codex":
        if tipo in {"item.started", "item.updated", "item.completed"}:
            item = objeto(d["item"])
            uso = texto(item["type"])
            if uso == "command_execution":
                texto(item["command"])
                yield chamada(uso, item)
            elif uso == "file_change":
                exigir(isinstance(item["changes"], list) and item["changes"])
                yield {"ferramenta": uso, "caminhos": [
                    texto(objeto(c)["path"]) for c in item["changes"]]}
            elif uso == "mcp_tool_call":
                yield chamada(texto(item["server"]) + "/" + texto(item["tool"]),
                               item["arguments"])
            elif uso == "web_search":
                yield chamada(uso, {})
            elif uso not in {"agent_message", "reasoning", "todo_list"}:
                raise ValueError()
        elif tipo not in {"thread.started", "turn.started", "turn.completed"}:
            raise ValueError()
    elif formato == "rollout":
        payload = objeto(d["payload"])
        if tipo == "response_item":
            uso = texto(payload["type"])
            if uso == "function_call":
                yield chamada(payload["name"], carregar(texto(payload["arguments"])))
            elif uso == "custom_tool_call":
                texto(payload["input"])
                yield chamada(payload["name"], {})
            elif uso not in {"message", "reasoning", "function_call_output", "custom_tool_call_output"}:
                raise ValueError()
        elif tipo not in {"session_meta", "turn_context", "event_msg"}:
            raise ValueError()
    else:
        raise ValueError()
