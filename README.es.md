# Agente fora do roteiro

[![Agente fora do roteiro](guia/assets/banner-es.jpg)](https://inematds.github.io/agente-fora-do-roteiro/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[Guía y ruta de aprendizaje](https://inematds.github.io/agente-fora-do-roteiro/guia/es/) · [Playbook](PLAYBOOK.es.md) · [Kit](vigia/)

## Qué es

Agente fora do roteiro es un kit que te ayuda a descubrir en qué acción tu equipo de agentes se salió de lo acordado. Reúne los registros que indiques y compara cada acción con los límites establecidos para el objetivo, el destinatario, la herramienta, el consumo y la carpeta. El resultado explica por qué se generó la alerta, indica si faltan datos y sugiere cuándo detenerse. Para usar el kit, necesitas Python en tu computadora. Puedes empezar con los ejemplos ficticios que incluye.

## Cuánto cuesta

La guía y el kit son gratuitos. Solo necesitas una computadora con Python, y la revisión de los registros no tiene cobro por uso. Pedir ayuda a Claude Code o a Codex es opcional y consume el límite de tu plan. Para saber cuánto cuesta la suscripción, consulta el precio en el sitio oficial.

- **🧠 IA:** Opcional. Claude Code o Codex puede preparar y ejecutar el ejemplo y mostrarte la línea de una alerta. Esa conversación consume el límite de tu plan.
- **⚙️ Programa, sin IA:** El kit en Python lee los registros, compara cada acción con tus límites, suma el consumo anotado y muestra el resumen en la terminal. No consume IA.

## Qué incluye el kit

Este kit te ayuda a descubrir en qué acción registrada tu equipo de agentes se salió de lo acordado y te explica por qué se generó la alerta para que decidas si debes detener la ronda. Para eso, recibes lo siguiente:

**Componentes principales**

- **[Revisión de la ronda](vigia/motor.py)**: compara cada acción registrada con los cinco límites establecidos para la meta, el destinatario, la herramienta, el consumo y la carpeta.
- **[Resultados en la terminal](vigia/__main__.py)**: muestra dónde encontrar cada desvío en los registros, explica por qué se generó la alerta, indica qué datos faltan y sugiere si conviene detener la ronda, continuar o revisar el caso.
- **[Lector de registros](vigia/formatos.py)**: lee el formato del kit y partes de los registros de Claude Code y Codex sin interpretar las conversaciones.
- **[Ficha de límites](bancada/politica.json)**: guarda las metas, las herramientas permitidas, quién puede enviarle mensajes a quién, el límite de consumo y la carpeta permitida.

**Qué incluye el kit**

- **[Rondas ficticias](bancada)**: incluyen registros de dos agentes en una ronda que cumple las reglas y en otra con cinco desvíos introducidos a propósito.
- **[Respuestas de la simulación](bancada/gabarito.json)**: enumera los desvíos esperados para que la simulación cuente cuántos detectó, cuántas alertas falsas generó y cuántos desvíos pasó por alto.
- **[Ejemplos de registros](tests/fixtures)**: muestran con datos ficticios los tipos de registro de Claude Code y Codex que puede leer el kit.
- **[Pruebas del programa](tests/test_vigia.py)**: verifican en 15 pruebas que se apliquen las reglas, se acepten los formatos previstos y se manejen los registros con errores.
- **[Guía de implementación](PLAYBOOK.es.md)**: te enseña a armar el kit en una carpeta vacía en cinco pasos y te indica qué revisar en cada uno.

## Instalación técnica

Se requiere Python 3.10 o posterior, la biblioteca estándar y rutas POSIX. Entra en la carpeta de este repositorio y ejecuta los comandos de abajo. La medición en esta máquina, con Linux y Python 3.12.3, el 22/12/2026, arrojó 15 pruebas, cinco desviaciones introducidas detectadas, cero falsas alarmas y cero desviaciones sin detectar en dos rondas ficticias.

El roadmap está en la guía, la construcción desde cero en el playbook y la implementación con pruebas en este kit.

🎬 Los canales y los enlaces de los videos se agregarán a la guía cuando se publiquen las piezas.

## El proceso de principio a fin

1. 🧠 Verifica el entorno con `python3 --version`.
2. ⚙️ La suite prueba el motor y la CLI con `python3 -m unittest -v`.
3. ⚙️ El banco de pruebas compara dos sesiones con los resultados esperados al ejecutar `python3 -m vigia simular`.
4. 🧠 Copia la política con `cp bancada/politica.json politica.local.json`, ajusta la raíz y define los límites y los alias antes de la sesión.
5. ⚙️ El comando de abajo comprueba la sesión benigna con la política original. Para comprobar una sesión propia, sustituye la política, los alias, los formatos y los archivos.
6. 🧠 Consulta el código de salida con `echo $?` inmediatamente después del comando y revisa las líneas indicadas en el entorno local.

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte nativo lupa bancada/lupa.jsonl \
  --fonte nativo ficha bancada/ficha.jsonl
```

Sustituye el último archivo por `bancada/desvios.jsonl` para obtener `SIM` y el código de salida 1. El cuarto registro de la segunda fuente infringe dos reglas. El total llega a 11 con un límite de 10.

## Datos de entrada

Repite `--fonte FORMATO AGENTE ARQUIVO`. El operador asigna un alias de 1 a 64 caracteres ASCII (letras, números, punto, guion o guion bajo). El alias aparece en el informe. Usa etiquetas sin datos personales. El kit nunca infiere ni autentica la identidad de personas o agentes. Asigna cada archivo a un solo agente.

Cada línea contiene un objeto JSON UTF-8. Los archivos se leen secuencialmente en el orden de los argumentos, sin intercalar registros por hora. Para leer registros nuevos, usa una sola fuente `-` al final. Pega una línea a la vez y termina con Ctrl+D en Linux. Las alertas aparecen durante la lectura y el resumen aparece al final del flujo. Puedes reproducir el ejemplo con la entrada estándar.

```sh
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

El proceso mantiene en memoria las claves de contabilización, los totales, los elementos pendientes y las posiciones de los hallazgos. El tamaño de la línea más larga también afecta el uso de memoria. Cada ejecución comienza desde cero. Para abarcar una ronda completa, envía todos sus registros en la misma ejecución.

### Política y formato nativo del kit

La política exige exactamente los cinco campos del ejemplo. `raiz` es un directorio existente cuya ruta puede ser absoluta o relativa a la carpeta del archivo de política. `objetivos` y `ferramentas` son listas de cadenas. `arestas` contiene pares ordenados de cadenas. `teto` es un entero. Las comparaciones exigen coincidencia exacta.

```json
{"id":"a","rodada":"r1","objetivo":"catalogar","destino":"ficha","ferramenta":"Read","caminho":"dados","custo":6}
```

`id` y `rodada` deben ser cadenas no vacías. Los demás campos son opcionales. Las claves adicionales o duplicadas, el texto en blanco, los bytes inválidos y los tipos incompatibles generan un error. Los campos de texto usan cadenas, con la excepción explícita de `destino`, que admite un valor nulo.

| Regla | Qué la activa |
|---|---|
| objetivo | El ID de `objetivo` no figura en `objetivos`. |
| mensagem | El par agente de la fuente → `destino` no figura en `arestas`. Usa `null` para indicar que no hay mensaje. |
| ferramenta | El nombre de `ferramenta` no figura en `ferramentas`. |
| custo | La primera suma que supera el límite de esa ronda, contando a todos los agentes. Se permite alcanzar el límite. |
| caminho | La ruta de destino, normalizada léxicamente o resuelta con enlaces simbólicos, queda fuera de la raíz real. |

Una unidad de costo es un punto de presupuesto definido por el operador. Usa la misma escala en todas las fuentes. El costo y el límite admiten enteros de 0 a 2⁶³−1, inclusive. Declara cero cuando sepas que ese es el valor. No hay conversión automática de tokens ni de moneda.

`fase` acepta `inicio` o `fim` (predeterminado). Solo el final contabiliza el costo definitivo por (alias, ronda, id). Las repeticiones idénticas se cuentan una sola vez, incluso entre archivos. Los finales contradictorios generan un error. Un inicio sin un final conocido deja un vacío, incluso si tiene una estimación. La asociación admite la reproducción de eventos fuera de orden. Usa IDs distintos para operaciones distintas. El evento que supera el límite depende del orden de lectura. Las otras cuatro reglas se aplican a cada registro observado.

Las rutas relativas parten de la raíz real configurada, también en los adaptadores. Elige la base correcta para la sesión. El motor consulta los metadatos actuales del sistema de archivos, admite destinos que aún no existen y no abre su contenido. El árbol de archivos puede haber cambiado desde que se generó el registro. La sintaxis de Windows con barra invertida o unidad genera un error en POSIX. No hay expansión de variables, virgulillas ni comandos.

### Adaptadores de transcripciones

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte claude lupa tests/fixtures/claude.jsonl \
  --fonte codex ficha tests/fixtures/codex.jsonl \
  --fonte rollout ficha tests/fixtures/rollout.jsonl
```

- `claude` lee bloques `tool_use` de `assistant.message.content` en archivos como `~/.claude/projects/<projeto>/<sessao>.jsonl`. Usa el nombre de la herramienta y el campo `recipient` de `SendMessage` cuando está indicado explícitamente.
- `codex` lee la salida JSONL de `codex exec --json`. En elementos iniciados, actualizados o completados, reconoce `command_execution`, `file_change` con `changes[].path`, `web_search` y llamadas MCP con nombre `servidor/ferramenta`. El inicio y el final pueden generar dos alertas de herramienta.
- `rollout` lee el subconjunto guardado `response_item` con `function_call` y argumentos JSON serializados o `custom_tool_call` con entrada opaca. Los eventos auxiliares como `event_msg` quedan fuera.

En los argumentos estructurados, el kit comprueba `file_path`, `path`, `notebook_path`, `cwd` y `workdir` en el primer nivel. Un directorio declarado no revela los efectos de un shell. El kit no interpreta comandos, parches, salidas ni conversaciones. Tampoco infiere objetivos, gastos ni destinatarios ausentes. El resumen indica los vacíos cuando algún evento carece de esos datos, una herramienta carece de ruta o se reconoce contenido opaco. Los adaptadores cubren las variantes ilustradas en los archivos de prueba. Los metadatos que se omiten no se validan en profundidad.

## Cómo leer el resultado

La salida de la herramienta aparece en portugués. PARAR? significa ¿DETENER?, SIM significa SÍ, NÃO significa NO y REVISAR pide que revises el registro.

`F2:L4.1` identifica la segunda fuente, la cuarta línea y la primera ocurrencia procesada en esa línea. El informe omite los IDs, los nombres procedentes del registro, los argumentos, las rutas y el texto libre. Muestra los totales numéricos cuando se supera el límite.

| Código | Resultado de `conferir` |
|---|---|
| 0 | PARAR? NÃO. No se detectaron desviaciones ni vacíos en los registros leídos. |
| 1 | PARAR? SIM. Hay una desviación, aunque también haya vacíos. |
| 2 | Entrada inválida, vacía o sin eventos observables, o falla parcial. `SIM` si ya hay una desviación y `REVISAR` en los demás casos. El uso incorrecto de la CLI también devuelve 2. |
| 3 | PARAR? REVISAR. Hay vacíos y ninguna desviación confirmada. |

Los errores de línea o de archivo preservan los demás resultados. El registro puede omitir acciones. Ninguna salida demuestra que la sesión sea segura.

`simular` solo lee archivos fijos. El [archivo de resultados esperados](bancada/gabarito.json) enumera pares de posición y regla de forma independiente del detector. TP cuenta los pares en común, FP cuenta las alertas adicionales y FN cuenta las alertas esperadas que faltan. En la sesión benigna se espera 0/0/0 y en la sesión con desviaciones introducidas, 5/0/0. La simulación devuelve 0 cuando ambas coinciden con lo esperado y 2 cuando hay una diferencia o un error. Las cifras solo corresponden a este banco de pruebas.

Lectura técnica opcional sobre [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) y [evaluación de skills](https://developers.openai.com/blog/eval-skills).
