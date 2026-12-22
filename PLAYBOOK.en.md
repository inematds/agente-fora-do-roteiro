# Build Vigia in an empty directory

You will assemble a CLI that reads local logs, applies an external policy and identifies which lines to review. Use the source files in this kit as building material. Run the commands in a single Bash session, starting at the root of the original repository. Tested on Linux with Python 3.12.3. Requires Python 3.10+ and uses no external packages or paid API calls.

```text
JSON policy ────────────────────────────────┐
                                            v
JSONL or stdin → formatos.py → events → motor.py → reasons and decision
                                            │
bancada/gabarito.json → __main__.py ← position–rule pairs
                              └→ TP, FP, FN
```

## Files used in the build

```text
vigia/
  __init__.py             package version
  formatos.py             validation and extraction for the four formats
  motor.py                policy, five rules and reporting
  __main__.py             arguments, simulation and comparison
bancada/
  politica.json           operator-defined limits
  lupa.jsonl              start and end records for the first agent
  ficha.jsonl             second agent at the limit
  desvios.jsonl           alternative with violations
  gabarito.json           expected pairs per session
tests/
  __init__.py             test discovery
  test_vigia.py           unit tests and CLI process tests
  fixtures/
    claude.jsonl          mock tool blocks
    codex.jsonl           mock items and changes
    rollout.jsonl         mock serialised call
README.md                 operation and data contract
PLAYBOOK.md               these build instructions
FALHAS.md                 recorded fixes
LICENSE                   MIT
.gitignore                local exclusions
```

## 1. 🧠 Prepare the directory

Save the source path before changing directories. The command creates a unique empty directory inside the project.

```sh
KIT="$PWD"
DESTINO=$(mktemp -d "$KIT/montagem.XXXXXXXX")
cd "$DESTINO"
mkdir -p vigia bancada tests/fixtures
cp "$KIT"/{README.md,PLAYBOOK.md,FALHAS.md,LICENSE,.gitignore} .
cp "$KIT/vigia/__init__.py" vigia/
python3 -c 'import sys, vigia; assert sys.version_info >= (3,10); print(vigia.__version__)'
```

Check that the version is `0.1.0`.

## 2. 🧠 Extract the observable data

Set up [formatos.py](vigia/formatos.py). The `carregar` function rejects duplicate keys. In `nativo`, the expression `exigidos <= d.keys() <= exigidos | opcionais` requires all mandatory fields and allows only the declared optional fields alongside them. In `adaptar`, each call yields only the data the rules need.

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

Check for `claude 2`, `codex 3` and `rollout 1`. The Codex fixture includes two observations of the command and one file change.

## 3. 🧠 Set up the rules and test data

Copy [motor.py](vigia/motor.py) and the fixed test data. In `Vigia.custo`, the condition `antes <= self.p["teto"] < self.totais[rodada]` marks the first time the limit is exceeded. In `fora`, compare the lexical path and the real path separately to preserve the effect of symbolic links that precede `..`.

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

Check that there are three records and that the result is `PARAR? NÃO`. The initial six-point estimate was excluded from the total.

## 4. ⚙️ Connect the CLI and compare with the expected results

In [__main__.py](vigia/__main__.py), `medir` computes the intersection and both set differences. The position is part of the pair. Flagging the right rule on the wrong line produces one FP and one FN.

```sh
cp "$KIT/vigia/__main__.py" vigia/
python3 -m vigia simular
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

Check for `TP=5 FP=0 FN=0` in the session with deliberately introduced violations. Reading `lupa` on its own ends with `NÃO`.

## 5. ⚙️ Verify the build

```sh
cp "$KIT"/tests/*.py tests/
python3 -m unittest -v
```

Check for 15 tests and `OK`. The regression cases in [test_vigia.py](tests/test_vigia.py) cover the issues recorded in [FALHAS.md](FALHAS.md). If a partial error occurs, locate the source and line. Check the encoding, format and fields before running the check again.

## Operation

The program runs on demand and prints to the terminal. It does not install a scheduled job or store transcripts. Press Ctrl+D to end standard input and get the summary. Ctrl+C interrupts execution before the analysis completes. To adapt the kit, create a local policy outside `bancada/` and use the operator-defined aliases described in the [data contract](README.en.md).
