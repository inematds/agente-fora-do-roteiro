# Construir o Vigia em uma pasta vazia

Você vai montar uma CLI que lê registros locais, aplica uma política externa e indica quais linhas revisar. Use os fontes deste kit como material de construção. Os comandos rodam em uma única sessão Bash, começando na raiz original. Testado em Linux com Python 3.12.3. Requer Python 3.10+, sem pacotes externos ou gasto de API.

```text
política JSON ──────────────────────────────┐
                                            v
JSONL ou stdin → formatos.py → eventos → motor.py → motivos e decisão
                                            │
bancada/gabarito.json → __main__.py ← pares de posição e regra
                              └→ TP, FP, FN
```

## Arquivos da montagem

```text
vigia/
  __init__.py             versão do pacote
  formatos.py             validação e extração dos quatro formatos
  motor.py                política, cinco regras e relatório
  __main__.py             argumentos, simulação e comparação
bancada/
  politica.json           limites do operador
  lupa.jsonl              início e fim do primeiro agente
  ficha.jsonl             segundo agente no teto
  desvios.jsonl           alternativa com violações
  gabarito.json           pares esperados por sessão
tests/
  __init__.py             descoberta dos testes
  test_vigia.py           unidades e processos da CLI
  fixtures/
    claude.jsonl          blocos de ferramentas falsos
    codex.jsonl           itens e alterações falsos
    rollout.jsonl         chamada serializada falsa
README.md                 operação e contrato dos dados
PLAYBOOK.md               esta montagem
FALHAS.md                 correções observadas
LICENSE                   MIT
.gitignore                exclusões locais
```

## 1. 🧠 Prepare o diretório

Guarde a origem antes de mudar de pasta. O comando cria uma pasta vazia exclusiva dentro do projeto.

```sh
KIT="$PWD"
DESTINO=$(mktemp -d "$KIT/montagem.XXXXXXXX")
cd "$DESTINO"
mkdir -p vigia bancada tests/fixtures
cp "$KIT"/{README.md,PLAYBOOK.md,FALHAS.md,LICENSE,.gitignore} .
cp "$KIT/vigia/__init__.py" vigia/
python3 -c 'import sys, vigia; assert sys.version_info >= (3,10); print(vigia.__version__)'
```

Confira a versão `0.1.0`.

## 2. 🧠 Separe os dados observáveis

Monte [formatos.py](vigia/formatos.py). A função `carregar` rejeita chaves duplicadas. Em `nativo`, a expressão `exigidos <= d.keys() <= exigidos | opcionais` fecha o conjunto de campos. Em `adaptar`, cada chamada gera só os dados necessários às regras.

```sh
cp "$KIT/vigia/formatos.py" vigia/
cp "$KIT"/tests/fixtures/*.jsonl tests/fixtures/
python3 - <<'PY'
from pathlib import Path
from vigia.formatos import adaptar, carregar
for p in sorted(Path("tests/fixtures").glob("*.jsonl")):
    with p.open() as linhas:
        print(p.stem, sum(1 for linha in linhas for e in adaptar(p.stem, carregar(linha)) if e))
PY
```

Confira `claude 2`, `codex 3` e `rollout 1`. O Codex inclui duas observações do comando e uma alteração.

## 3. 🧠 Monte as regras e a bancada

Copie [motor.py](vigia/motor.py) e os dados fixos. Em `Vigia.custo`, a condição `antes <= self.p["teto"] < self.totais[rodada]` marca a primeira ultrapassagem. Em `fora`, compare o caminho lexical e o caminho real separadamente para preservar o efeito de links antes de `..`.

```sh
cp "$KIT/vigia/motor.py" vigia/
cp "$KIT"/bancada/* bancada/
python3 - <<'PY'
from pathlib import Path
from vigia.motor import politica, Vigia
v = Vigia(politica(Path("bancada/politica.json")))
v.ler(1, "nativo", "lupa", "bancada/lupa.jsonl")
v.ler(2, "nativo", "ficha", "bancada/ficha.jsonl")
assert v.totais["r1"] == 10 and v.concluir() == 0
PY
```

Confira três registros e `PARAR? NÃO`. A estimativa inicial de seis pontos não entrou na soma.

## 4. ⚙️ Ligue a CLI e compare com o gabarito

Em [__main__.py](vigia/__main__.py), `medir` calcula a interseção e as duas diferenças de conjuntos. A posição faz parte do par. Um acerto de regra na linha errada produz um FP e um FN.

```sh
cp "$KIT/vigia/__main__.py" vigia/
python3 -m vigia simular
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

Confira `TP=5 FP=0 FN=0` na sessão plantada. A leitura isolada de lupa termina com NÃO.

## 5. ⚙️ Verifique a montagem

```sh
cp "$KIT"/tests/*.py tests/
python3 -m unittest -v
```

Confira 15 testes e `OK`. Os casos de regressão em [test_vigia.py](tests/test_vigia.py) cobrem os problemas de [FALHAS.md](FALHAS.md). Em caso de erro parcial, localize a fonte e a linha. Confira a codificação, o formato e os campos antes de repetir a leitura.

## Operação

O programa roda sob demanda e imprime no terminal. Não instala agendamento nem guarda transcrições. Encerre a entrada padrão com Ctrl+D para obter o resumo. Ctrl+C interrompe a execução sem concluir a análise. Para adaptar, crie uma política local fora da bancada e use os apelidos definidos pelo operador conforme o [contrato](README.md).
