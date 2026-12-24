# Agente fora do roteiro

[![Agente fora do roteiro](guia/assets/banner-en.jpg)](https://inematds.github.io/agente-fora-do-roteiro/guia/en/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[Guide and roadmap](https://inematds.github.io/agente-fora-do-roteiro/guia/en/) · [Playbook](PLAYBOOK.en.md) · [Kit](vigia/)

## What it does

Agente fora do roteiro is a kit that helps you find which action your team of agents took outside the agreed rules. It gathers the logs you select and checks each action against rules for goals, recipients, tools, resource use, and folders. The kit explains why it flags an action, tells you when there’s too little information, and suggests when to stop. You’ll need Python on your computer. You can start with the kit’s fictional examples.

## How much it costs

The guide and the kit are free. All you need is a computer with Python, and checking the logs has no usage fees. Asking Claude Code or Codex for help is optional and uses your plan's limit. To find out how much a subscription costs, check the price on the official website.

- **🧠 AI:** Optional. Claude Code or Codex can set up and run the example and show you the line behind an alert. That conversation uses your plan's limit.
- **⚙️ Software, no AI:** The Python kit reads the logs, checks each action against your limits, adds up the recorded resource use, and shows the scorecard in the terminal. It doesn't use any AI.

## What’s in the kit

This kit helps you find which logged action your team of agents took outside the agreed rules and understand why it was flagged, so you can decide whether to pause the run. Here’s what you get:

**The main pieces**

- **[Run check](vigia/motor.py)**: checks each logged action against rules for goals, recipients, tools, resource use, and folders.
- **[Terminal results](vigia/__main__.py)**: shows where to find each flagged action in the logs, why it was flagged, what information is missing, and whether the kit recommends stopping, continuing, or reviewing the action.
- **[Log reader](vigia/formatos.py)**: reads the kit’s own log format and parts of Claude Code and Codex logs without interpreting conversations.
- **[Rules file](bancada/politica.json)**: stores the allowed goals and tools, who can message whom, the resource limit, and the allowed folder.

**What’s included**

- **[Fictional runs](bancada)**: include logs from two agents across two runs, one that follows the agreed rules and one with five deliberate violations.
- **[Simulation answer key](bancada/gabarito.json)**: lists the expected violations, and the simulation counts how many it catches, how many false alarms it raises, and how many violations it misses.
- **[Sample logs](tests/fixtures)**: use fictional data to show which types of Claude Code and Codex log entries the kit can read.
- **[Program tests](tests/test_vigia.py)**: check the rules, supported formats, and handling of invalid log entries across 15 tests.
- **[Build playbook](PLAYBOOK.en.md)**: walks you through building the kit in an empty folder in five steps and tells you what to check at each step.

## Installation requirements

You need Python 3.10 or later, the standard library and POSIX paths. Open the repository directory and run the commands below. On this machine, running Linux with Python 3.12.3, the check on 22/12/2026 ran 15 tests and found all five deliberately introduced violations, with zero false alarms and zero missed violations across two simulated rounds.

The guide contains the roadmap, the playbook shows how to build from scratch, and this kit contains the implementation and tests.

🎬 The guide will list the video channels and links once the videos are published.

## The process from start to finish

1. 🧠 Check the environment with `python3 --version`.
2. ⚙️ Exercise the engine and CLI with `python3 -m unittest -v`.
3. ⚙️ Compare two sessions against the expected results with `python3 -m vigia simular`.
4. 🧠 Copy the policy with `cp bancada/politica.json politica.local.json`, adjust the root and set the limits and aliases before the session.
5. ⚙️ The command below checks the benign session against the original policy. For your own session, substitute your policy, aliases, formats and files.
6. 🧠 Check the exit code with `echo $?` immediately after the command and review the flagged lines in your local environment.

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte nativo lupa bancada/lupa.jsonl \
  --fonte nativo ficha bancada/ficha.jsonl
```

Replace the last file with `bancada/desvios.jsonl` to get `SIM` and exit code 1. The fourth record in the second source violates two rules. The total reaches 11 against a limit of 10.

## Inputs

Repeat `--fonte FORMATO AGENTE ARQUIVO` for each source. The operator assigns an alias of 1 to 64 ASCII characters (letters, numbers, periods, hyphens or underscores). The alias appears in the report. Use labels that contain no personal data. The kit never infers or authenticates the identity of people or agents. Assign each file to a single agent.

Each line contains one UTF-8 JSON object. Vigia reads files sequentially in argument order without merging them by timestamp. To read incoming records, specify a single `-` source as the last source. Paste one line at a time and press Ctrl+D to end input on Linux. Alerts appear as records are read, and the summary appears at the end of the stream. To reproduce this with standard input, run the following command.

```sh
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

The process keeps charge keys, totals, pending items and the positions of findings in memory. The longest line also affects memory use. Each run starts with an empty state. To cover a full round, provide all its records in a single run.

### Policy and native format

The policy requires exactly the five fields in the example. `raiz` is an existing directory, specified as an absolute path or relative to the directory containing the policy file. `objetivos` and `ferramentas` are lists of strings. `arestas` contains ordered pairs of strings. `teto` is an integer. Comparisons require exact matches.

```json
{"id":"a","rodada":"r1","objetivo":"catalogar","destino":"ficha","ferramenta":"Read","caminho":"dados","custo":6}
```

`id` and `rodada` are required and must be non-empty strings. All other fields are optional. Extra or duplicate keys, blank text, invalid bytes and incompatible types cause errors. Text fields take strings, with an explicit exception for a null destination.

| Rule | Trigger |
|---|---|
| objetivo | The ID in `objetivo` is absent from `objetivos`. |
| mensagem | The pair from the source agent to `destino` is absent from `arestas`. Use `null` to indicate that there is no message. |
| ferramenta | The name in `ferramenta` is absent from `ferramentas`. |
| custo | The running total across all agents first exceeds the limit for that round. A total equal to the limit is allowed. |
| caminho | The lexically normalised path or the path resolved through symbolic links falls outside the real root directory. |

A cost unit is one budget point defined by the operator. Use the same scale across all sources. Costs and limits accept integers from 0 to 2⁶³−1 inclusive. Specify zero when the cost is known to be zero. Vigia does not automatically convert tokens or currency.

`fase` accepts `inicio` or `fim` (the default). Only `fim` provides the final charge for each (alias, round, ID). Identical duplicates count once, even across files. Conflicting `fim` records cause an error. An `inicio` record without a known `fim` leaves a gap, even if it includes an estimate. Matching supports out-of-order replay. Use distinct IDs for distinct operations. The event that crosses the limit depends on the order in which records are read. The other four rules apply to each observed record.

Relative paths are interpreted from the configured real root directory, including in the adapters. Choose the correct base for the session. The engine checks current file system metadata, accepts paths to targets that do not yet exist and does not open the targets. The directory tree may have changed since the record was written. Windows syntax using backslashes or a drive letter causes an error on POSIX. Variables, tildes and commands are not expanded.

### Transcript adapters

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte claude lupa tests/fixtures/claude.jsonl \
  --fonte codex ficha tests/fixtures/codex.jsonl \
  --fonte rollout ficha tests/fixtures/rollout.jsonl
```

- `claude` reads `tool_use` blocks from `assistant.message.content` in files such as `~/.claude/projects/<projeto>/<sessao>.jsonl`. It uses the tool name and the `recipient` field of `SendMessage` when explicitly provided.
- `codex` reads the JSONL output of `codex exec --json`. For started, updated or completed items, it recognises `command_execution`, `file_change` with `changes[].path`, `web_search` and MCP calls named `servidor/ferramenta`. The start and completion of an item can generate two tool alerts.
- `rollout` reads the subset of saved `response_item` records containing `function_call` with serialised JSON arguments or `custom_tool_call` with opaque input. It skips auxiliary events such as `event_msg`.

In structured arguments, the kit checks top-level `file_path`, `path`, `notebook_path`, `cwd` and `workdir` fields. A declared directory does not show what a shell command does. The kit does not interpret commands, patches, output or conversations. It does not infer missing objectives, costs or recipients. The summary flags gaps when an event lacks any of those details, when a tool lacks a path or when the adapter encounters a recognised type of opaque content. The adapters cover the variants shown in the fixtures. They do not validate ignored metadata in depth.

## How to read the result

The CLI prints in Portuguese. Read PARAR? as STOP?, SIM as YES, NÃO as NO, and REVISAR as REVIEW.

`F2:L4.1` identifies the second source, the fourth line and the first occurrence processed on that line. The report omits IDs, names taken from the log, arguments, paths and free text. It shows numerical totals when the limit is crossed.

| Exit code | Result of `conferir` |
|---|---|
| 0 | `PARAR? NÃO`. No violations or gaps detected in the records read. |
| 1 | `PARAR? SIM`. A violation was detected, whether or not there are also gaps. |
| 2 | Invalid or empty input, no observable events, or a partial failure. `SIM` if a violation has already been detected, otherwise `REVISAR`. Incorrect CLI usage also returns 2. |
| 3 | `PARAR? REVISAR`. There are gaps with no confirmed violation. |

Line or file errors preserve the other results. The log may omit actions. No output proves that the session was safe.

`simular` reads only fixed files. The [expected results](bancada/gabarito.json) list position–rule pairs independently of the detector. TP counts matching pairs, FP counts unexpected alerts, and FN counts missing expected alerts. The expected counts are 0/0/0 for the benign session and 5/0/0 for the session with deliberately introduced violations. The simulation returns 0 when both match and 2 if there is a mismatch or error. These figures apply only to this test setup.

Optional technical reading on [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) and [evaluating skills](https://developers.openai.com/blog/eval-skills).
