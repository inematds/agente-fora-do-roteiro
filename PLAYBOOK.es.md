# Construir Vigia en una carpeta vacía

Vas a construir una CLI que lee registros locales, aplica una política externa e indica qué líneas debes revisar. Usa el código fuente de este kit como material de construcción. Ejecuta los comandos en una sola sesión de Bash, desde la raíz original del repositorio. Se probó en Linux con Python 3.12.3. Requiere Python 3.10 o posterior y funciona sin paquetes externos ni costos de API.

```text
política JSON ──────────────────────────────┐
                                            v
JSONL o stdin → formatos.py → eventos → motor.py → motivos y decisión
                                            │
bancada/gabarito.json → __main__.py ← pares de posición y regla
                              └→ TP, FP, FN
```

## Archivos para la construcción

```text
vigia/
  __init__.py             versión del paquete
  formatos.py             validación y extracción de los cuatro formatos
  motor.py                política, cinco reglas e informe
  __main__.py             argumentos, simulación y comparación
bancada/
  politica.json           límites del operador
  lupa.jsonl              inicio y fin del primer agente
  ficha.jsonl             segundo agente justo en el límite
  desvios.jsonl           alternativa con infracciones
  gabarito.json           pares esperados por sesión
tests/
  __init__.py             detección de las pruebas
  test_vigia.py           unidades y procesos de la CLI
  fixtures/
    claude.jsonl          bloques ficticios de herramientas
    codex.jsonl           elementos y cambios ficticios
    rollout.jsonl         llamada serializada ficticia
README.md                 operación y contrato de datos
PLAYBOOK.md               este procedimiento
FALHAS.md                 correcciones observadas
LICENSE                   MIT
.gitignore                exclusiones locales
```

## 1. 🧠 Prepara el directorio

Guarda la ruta de origen antes de cambiar de carpeta. El comando crea una carpeta vacía con un nombre único dentro del proyecto.

```sh
KIT="$PWD"
DESTINO=$(mktemp -d "$KIT/montagem.XXXXXXXX")
cd "$DESTINO"
mkdir -p vigia bancada tests/fixtures
cp "$KIT"/{README.md,PLAYBOOK.md,FALHAS.md,LICENSE,.gitignore} .
cp "$KIT/vigia/__init__.py" vigia/
python3 -c 'import sys, vigia; assert sys.version_info >= (3,10); print(vigia.__version__)'
```

Comprueba que se muestre la versión `0.1.0`.

## 2. 🧠 Extrae los datos observables

Prepara [formatos.py](vigia/formatos.py). La función `carregar` rechaza claves duplicadas. En `nativo`, la expresión `exigidos <= d.keys() <= exigidos | opcionais` exige todos los campos obligatorios y solo permite los obligatorios y los opcionales. En `adaptar`, cada llamada genera únicamente los datos necesarios para aplicar las reglas.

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

Comprueba que se muestren `claude 2`, `codex 3` y `rollout 1`. Codex incluye dos observaciones del comando y un cambio.

## 3. 🧠 Incorpora las reglas y el banco de pruebas

Copia [motor.py](vigia/motor.py) y los datos fijos. En `Vigia.custo`, la condición `antes <= self.p["teto"] < self.totais[rodada]` marca la primera vez que se supera el límite. En `fora`, compara la ruta léxica y la ruta real por separado para preservar el efecto de los enlaces antes de `..`.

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

Comprueba que se muestren tres registros y `PARAR? NÃO`. La estimación inicial de seis puntos quedó fuera de la suma.

## 4. ⚙️ Conecta la CLI y compara con los resultados esperados

En [__main__.py](vigia/__main__.py), `medir` calcula la intersección y las dos diferencias entre conjuntos. La posición forma parte del par. Detectar la regla correcta en la línea equivocada genera un FP y un FN.

```sh
cp "$KIT/vigia/__main__.py" vigia/
python3 -m vigia simular
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

Comprueba `TP=5 FP=0 FN=0` en la sesión con desviaciones introducidas. La lectura de `lupa` por sí sola termina con `NÃO`.

## 5. ⚙️ Verifica la construcción

```sh
cp "$KIT"/tests/*.py tests/
python3 -m unittest -v
```

Comprueba que se ejecuten 15 pruebas y aparezca `OK`. Los casos de regresión en [test_vigia.py](tests/test_vigia.py) cubren los problemas documentados en [FALHAS.md](FALHAS.md). Si hay un error parcial, localiza la fuente y la línea. Comprueba la codificación, el formato y los campos antes de repetir la lectura.

## Operación

El programa se ejecuta bajo demanda e imprime los resultados en la terminal. No configura tareas programadas ni guarda transcripciones. Cierra la entrada estándar con Ctrl+D para obtener el resumen. Ctrl+C interrumpe la ejecución sin completar el análisis. Para adaptarlo, crea una política local fuera del banco de pruebas y usa los alias definidos por el operador según el [contrato de datos](README.es.md).
