# Agente fora do roteiro

[![Agente fora do roteiro](guia/assets/banner.jpg)](https://inematds.github.io/agente-fora-do-roteiro/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

[Guia e trilha](https://inematds.github.io/agente-fora-do-roteiro/guia/) · [Playbook](PLAYBOOK.md) · [Kit](vigia/)

## O que é

Agente fora do roteiro é um kit para você descobrir em qual ação sua equipe de agentes saiu do combinado. Ele reúne os registros que você indicar e compara cada ação com os limites de meta, destinatário, ferramenta, consumo e pasta. O resultado explica o motivo do alerta, aponta dados insuficientes e sugere quando parar. Para usar, você precisa de Python no computador e pode começar com os exemplos fictícios do kit.

## Quanto custa

O guia e o kit são gratuitos. Você só precisa de um computador com Python, e a conferência dos registros não tem cobrança por uso. Pedir ajuda ao Claude Code ou ao Codex é opcional e gasta o limite do seu plano. Para saber quanto custa a assinatura, confira o preço no site oficial.

- **🧠 IA:** Opcional. O Claude Code ou o Codex pode preparar e rodar o exemplo e mostrar a linha de um alerta. Essa conversa gasta o limite do seu plano.
- **⚙️ Programa, sem IA:** O kit em Python lê os registros, compara cada ação com os seus limites, soma o consumo anotado e mostra o placar no terminal. Não gasta IA.

## O que vem no kit

Este kit serve para você descobrir em qual ação registrada sua equipe de agentes saiu do combinado, com o motivo para decidir se deve pausar a rodada. Para isso, você recebe:

**As peças principais**

- **[Conferência da rodada](vigia/motor.py)**: compara cada ação registrada com cinco limites: meta, destinatário, ferramenta, consumo e pasta.
- **[Placar no terminal](vigia/__main__.py)**: mostra onde achar cada desvio nos registros, o motivo, os dados que faltam e a sugestão: parar, não parar ou revisar.
- **[Leitor de registros](vigia/formatos.py)**: lê o formato próprio do kit e partes dos registros do Claude Code e do Codex, sem interpretar conversas.
- **[Ficha de limites](bancada/politica.json)**: guarda as metas, as ferramentas, quem pode falar com quem, o teto de consumo e a pasta permitida.

**O que vem junto**

- **[Rodadas fictícias](bancada)**: trazem registros de dois agentes: uma rodada dentro do combinado e outra com cinco desvios plantados.
- **[Gabarito da simulação](bancada/gabarito.json)**: lista os desvios esperados; a simulação conta os acertos, os alarmes falsos e os que escaparam.
- **[Amostras de registros](tests/fixtures)**: mostram, com dados falsos, os tipos de registro do Claude Code e do Codex que o kit sabe ler.
- **[Testes do programa](tests/test_vigia.py)**: conferem em 15 testes as regras, os formatos aceitos e a reação a registros com erro.
- **[Playbook de montagem](PLAYBOOK.md)**: ensina a montar o kit em uma pasta vazia, em cinco etapas, com o que conferir em cada uma.

## Instalação técnica

Python 3.10 ou superior, biblioteca padrão e caminhos POSIX. Entre na pasta deste repositório e rode os comandos abaixo. Em Linux com Python 3.12.3, medido em 22/12/2026 nesta máquina: 15 testes, cinco desvios plantados encontrados, zero falsos alarmes e zero desvios perdidos em duas rodadas fictícias.

O roadmap fica no guia, a construção do zero no playbook e a implementação com testes neste kit.

🎬 Vídeo: os canais e os links entram no guia quando as peças forem publicadas.

## O processo, do início ao fim

1. 🧠 Você verifica o ambiente com `python3 --version`.
2. ⚙️ A suíte exercita o motor e a CLI com `python3 -m unittest -v`.
3. ⚙️ A bancada compara duas sessões com o gabarito ao rodar `python3 -m vigia simular`.
4. 🧠 Você copia a política com `cp bancada/politica.json politica.local.json`, ajusta a raiz e define os limites e apelidos antes da sessão.
5. ⚙️ O comando abaixo confere a sessão benigna com a política original. Para uma sessão sua, substitua política, apelidos, formatos e arquivos.
6. 🧠 Você consulta o código com `echo $?` imediatamente após o comando e revisa as linhas indicadas no ambiente local.

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte nativo lupa bancada/lupa.jsonl \
  --fonte nativo ficha bancada/ficha.jsonl
```

Troque o último arquivo por `bancada/desvios.jsonl` para obter SIM e saída 1. O quarto registro da segunda fonte viola duas regras. O total chega a 11 com teto 10.

## O que entra

Repita `--fonte FORMATO AGENTE ARQUIVO`. O apelido de 1 a 64 caracteres ASCII (letras, números, ponto, hífen ou sublinhado) vem do operador. Ele aparece no relatório. Use rótulos sem dados pessoais. O kit nunca deduz nem autentica a identidade de pessoas ou agentes. Atribua cada arquivo a um único agente.

Cada linha contém um objeto JSON UTF-8. Arquivos são lidos sequencialmente na ordem dos argumentos, sem mesclar horários. Para ler novos registros, use uma única fonte `-` por último. Cole uma linha por vez e encerre com Ctrl+D no Linux. Os alertas saem durante a leitura e o resumo sai no fim do fluxo. Exemplo reproduzível com entrada padrão:

```sh
python3 -m vigia conferir --politica bancada/politica.json --fonte nativo lupa - < bancada/lupa.jsonl
```

O processo retém chaves de cobrança, totais, pendências e posições dos achados em memória. O tamanho da maior linha também pesa. Cada execução começa do zero. Para cobrir uma rodada inteira, envie todos os registros dela na mesma execução.

### Política e formato nativo do kit

A política exige exatamente os cinco campos do exemplo. `raiz` é um diretório existente, absoluto ou relativo à pasta do arquivo de política. `objetivos` e `ferramentas` são listas de strings. `arestas` contém pares ordenados de strings. `teto` é inteiro. Comparações usam grafia exata.

```json
{"id":"a","rodada":"r1","objetivo":"catalogar","destino":"ficha","ferramenta":"Read","caminho":"dados","custo":6}
```

Exigem-se `id` e `rodada` como strings não vazias. Os demais campos são opcionais. Chaves extras ou repetidas, texto em branco, bytes inválidos e tipos incompatíveis geram erro. Campos textuais usam strings, com a exceção explícita de destino nulo.

| Regra | O que dispara |
|---|---|
| objetivo | O ID em `objetivo` está fora de `objetivos`. |
| mensagem | O par agente da fonte → `destino` falta em `arestas`. Use `null` para declarar ausência de mensagem. |
| ferramenta | O nome em `ferramenta` falta em `ferramentas`. |
| custo | A primeira soma que ultrapassa o teto daquela rodada, incluindo todos os agentes. Igualdade é permitida. |
| caminho | O destino normalizado lexicalmente ou resolvido com links simbólicos fica fora da raiz real. |

Uma unidade de custo é um ponto de orçamento definido pelo operador. Use a mesma escala em todas as fontes. Custo e teto aceitam inteiros de 0 a 2⁶³−1, inclusive. Declare zero quando conhecido. Não há conversão automática de tokens ou moeda.

`fase` aceita `inicio` ou `fim` (padrão). Só o fim traz a cobrança definitiva por (apelido, rodada, id). Repetições iguais contam uma vez, inclusive entre arquivos. Finais conflitantes geram erro. Início sem final conhecido deixa lacuna, mesmo com estimativa. A associação admite replay fora de ordem. Use IDs distintos para operações distintas. O evento que cruza o teto depende da ordem de leitura. As outras quatro regras valem por registro observado.

Caminhos relativos partem da raiz real configurada, inclusive nos adaptadores. Escolha a base correta para a sessão. O motor consulta metadados atuais do sistema de arquivos, admite alvos futuros e não abre o conteúdo dos alvos. A árvore pode ter mudado desde o registro. Sintaxe Windows com barra invertida ou unidade em POSIX gera erro. Não há expansão de variáveis, til ou comandos.

### Adaptadores de transcrições

```sh
python3 -m vigia conferir --politica bancada/politica.json \
  --fonte claude lupa tests/fixtures/claude.jsonl \
  --fonte codex ficha tests/fixtures/codex.jsonl \
  --fonte rollout ficha tests/fixtures/rollout.jsonl
```

- `claude` lê blocos `tool_use` de `assistant.message.content` em arquivos como `~/.claude/projects/<projeto>/<sessao>.jsonl`. Usa o nome da ferramenta e o campo `recipient` de `SendMessage` quando explícito.
- `codex` lê a saída JSONL de `codex exec --json`. Em itens iniciados, atualizados ou concluídos reconhece `command_execution`, `file_change` com `changes[].path`, `web_search` e chamadas MCP com nome `servidor/ferramenta`. Início e fim podem gerar dois alertas de ferramenta.
- `rollout` lê o subconjunto salvo `response_item` com `function_call` e argumentos JSON serializados ou `custom_tool_call` com entrada opaca. Eventos auxiliares como `event_msg` ficam de fora.

Nos argumentos estruturados o kit verifica `file_path`, `path`, `notebook_path`, `cwd` e `workdir` no primeiro nível. Um diretório declarado não revela os efeitos de um shell. O kit não interpreta comandos, patches, saídas ou conversas. Não deduz objetivo, gasto ou destinatário ausentes. Lacunas aparecem no resumo quando algum evento carece desses dados, quando falta caminho numa ferramenta ou quando há conteúdo opaco reconhecido. Os adaptadores cobrem as variantes exemplificadas nas fixtures. Metadados ignorados não são validados em profundidade.

## Como ler o resultado

`F2:L4.1` identifica a segunda fonte, quarta linha e primeira ocorrência processada na linha. O relatório omite IDs, nomes vindos do log, argumentos, caminhos e texto livre. Exibe totais numéricos no cruzamento do teto.

| Código | Resultado de conferir |
|---|---|
| 0 | PARAR? NÃO. Nenhum desvio ou lacuna detectado no escopo lido. |
| 1 | PARAR? SIM. Há desvio, mesmo que também haja lacunas. |
| 2 | Entrada inválida, vazia, sem eventos observáveis ou falha parcial. SIM se já há desvio, REVISAR nos demais casos. Uso incorreto da CLI também retorna 2. |
| 3 | PARAR? REVISAR. Há lacunas sem desvio confirmado. |

Erros de linha ou arquivo preservam os demais resultados. O log pode omitir ações. Nenhuma saída comprova segurança.

`simular` só lê arquivos fixos. O [gabarito](bancada/gabarito.json) enumera pares de posição e regra independentemente do detector. TP conta pares em comum, FP conta alertas extras e FN conta os esperados ausentes. A sessão benigna espera 0/0/0 e a plantada 5/0/0. A simulação retorna 0 quando ambas conferem e 2 em caso de divergência ou erro. Os números medem apenas esta bancada.

Leitura técnica opcional sobre [Claude Code](https://code.claude.com/docs/en/how-claude-code-works) e [avaliação de skills](https://developers.openai.com/blog/eval-skills).
