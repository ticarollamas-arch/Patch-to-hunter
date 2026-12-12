# Manual de utilização — OpenSource Patch Hunter 1.0

## 1. Primeira execução

```bash
osph
```

O banner mostra o **provedor** (só aparece "conectado" depois de uma resposta real ou de `/health`), o **modelo**,
a **sessão** e o **estado** (inclusive se existe tarefa interrompida para retomar). Sem chave de IA o OSPH funciona
no modo local: análise, logs, patches, testes e relatórios não dependem de IA.

### Configurar IA (opcional)

**Muse da Meta (cérebro recomendado):** crie a chave em dev.meta.ai (Meta Model API, compatível com OpenAI) e rode
`osph config add-key meta`. O OSPH usa `https://api.meta.ai/v1` e escolhe sozinho o modelo `muse-spark…` mais
recente da sua conta (`/models` lista; `osph config model meta <id>` fixa). Com IA configurada, cada análise ganha a
etapa **triagem por IA**: o modelo lê o código de cada hipótese e opina *promissor / investigar / provável falso
positivo / por design*. A opinião reordena a lista e aparece em "o que você encontrou?", mas **nunca** muda o estado
de evidência. Pedido manual: "faz a triagem com a IA".

```bash
osph config add-key groq          # pede a chave sem mostrar; pode repetir para ter várias chaves
osph config add-key gemini
osph config model groq NOME-DO-MODELO   # opcional; vazio = escolha automática (prefere modelos "free")
osph config local qwen2.5-coder   # modelo local via Ollama (http://127.0.0.1:11434/v1), nada sai da máquina
osph config set osph.external_send ask      # ask | allow | deny  (envio de código à IA externa)
osph config set providers.priority '["groq","gemini","local"]'
osph health
```

Chaves também podem vir de variáveis de ambiente (separadas por vírgula): `GROQ_API_KEY`, `GEMINI_API_KEY`,
`MODEL_API_KEY` (Meta/Muse), `OPENROUTER_API_KEY`, `NVIDIA_API_KEY`, `CEREBRAS_API_KEY`, `SAMBANOVA_API_KEY`, `MISTRAL_API_KEY`,
`DEEPSEEK_API_KEY`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, `HF_TOKEN`, `GITHUB_MODELS_TOKEN`.
A URL de cada provedor pode ser trocada em `config.toml` (`[providers.groq] base_url = "..."`).

Custos: defina `price_in_per_mtok` / `price_out_per_mtok` por provedor e `providers.monthly_budget_usd`; o OSPH
registra o uso em SQLite e bloqueia chamadas quando o orçamento do mês acaba. `/usage` mostra o consumo da sessão.

## 2. Conversando

Não é preciso decorar comandos. Exemplos reais:

| Você diz | O que acontece |
|---|---|
| `oi` | "Olá, Ana! Como posso ajudar? …" |
| `pesquisa empresas que recompensam correções de segurança em projetos open source` | modo RESEARCH: catálogo oficial + verificação ao vivo (se você autorizar), com links, regras, escopo, recompensa, divulgação, política de IA e data da verificação |
| `quero trabalhar com Kubernetes` | modo SCOPE: mostra programas relacionados e pede o repositório/pasta/material |
| `analisa essa pasta ~/src/projeto` ou `analisa https://github.com/org/repo` | modo AUTO: identificação → programa → escopo → análise → causa raiz → severidade → revisão → relatório |
| `vou te mandar o log` | aguarda o log (cole várias linhas ou passe o caminho do arquivo) |
| `analisa essa imagem ~/print.png` / `lê esse pdf ~/relatorio.pdf` | leitura multimodal; diz como leu (OCR, pdftotext, modelo multimodal) ou que não conseguiu |
| `desenvolva a correção` | teste de regressão → BEFORE → patch mínimo → AFTER → suíte |
| `pesquisa se é duplicata` | git local + GitHub Issues/PRs + GHSA + OSV + NVD |
| `gere o relatório completo` | relatórios PT-BR/EN em `.txt` + artefatos |
| `autorizo testes locais` / `autorizo pesquisa online` / `autorizo enviar para a IA` | registra a autorização só para a sessão |
| `confirmo o impacto: …` | só depois de REPRODUCED; registra decisão sua |
| `isso é falso positivo` | marca o item em foco como FALSE_POSITIVE |

Colar um stack trace, um diff ou saída de testes direto na conversa também funciona: o OSPH identifica o tipo.
Para colar algo grande use `/paste` e termine com uma linha `FIM`.

## 3. Pausar, conversar e continuar

Durante uma tarefa aparece uma linha de progresso (`[5/9] static · arquivo · 37%`).

* **Ctrl+P** ou **F8** (ou `/pause`, ou Ctrl+C) → o OSPH para de agendar trabalho, suspende processos filhos
  (testes, git) com SIGSTOP, salva o checkpoint e só então diz:
  *"Pesquisa pausada. Seu progresso foi salvo. Precisa de alguma coisa, Ana?"*
  Se ainda estiver terminando o arquivo atual, ele diz "Pausando… aguardando ponto seguro" — nunca finge pausa.
* Pausado, pergunte à vontade: *O que você encontrou? Qual foi a causa raiz? Qual arquivo você está analisando?
  Qual é a severidade? Existe uma correção? Quais evidências você possui? Isso pode ser uma duplicata? Quanto da
  análise já foi concluído?*
* *"Pode continuar"* (ou `/resume`) → retoma exatamente do checkpoint (o cursor de arquivos é preservado).
* Fechou o terminal? `osph resume` reabre a última sessão e continua a tarefa de onde parou.
* `/stop` encerra com segurança preservando checkpoint e evidências. `/checkpoint` força um checkpoint.
  `/status` e `/tasks` mostram o estado real.

**Sobre FN + P:** a tecla Fn é tratada pelo firmware do teclado e normalmente não chega ao sistema operacional.
Rode `osph keys`, pressione Fn+P: se aparecer alguma sequência, copie para `[keys] extra_sequences` no
`~/.opensourcepatchhunter/config.toml`. Se nada aparecer, use Ctrl+P ou F8 (são os atalhos configurados por padrão).

## 4. Comandos com barra

`/pause /resume /stop /status /checkpoint /tasks /help` · `/provider [nome]` · `/model [nome]` · `/models` ·
`/health` · `/usage` · `/sessions` · `/new` · `/config [revoke]` · `/paste` · `/clear` · `/quit`

## 5. Autorizações (o que o OSPH faz sozinho e o que pergunta)

| Operação | Política |
|---|---|
| Análise estática local, patch em cópia isolada | automática |
| Executar testes no sandbox (rede desligada) | pergunta |
| Clonar repositório | pergunta |
| Consultar páginas oficiais / GitHub / OSV / NVD | pergunta (ou `osph.network_research = allow`) |
| Enviar conversa/código a IA **externa** | pergunta (ou `osph.external_send`); modelo local não precisa |
| Publicar issue/PR/relatório, testar produção, usar credenciais encontradas | **nunca** |

## 6. Estados de evidência (Protocolo Zero Especulação)

`UNVERIFIED` → `HYPOTHESIS` → `STATIC_SUPPORTED` → `REPRODUCED` → `SECURITY_IMPACT_CONFIRMED` →
`PATCH_CREATED` → `PATCH_VALIDATED`, além de `FALSE_POSITIVE` e `INSUFFICIENT_EVIDENCE`.

* `STATIC_SUPPORTED` exige fluxo fonte→sink rastreado (ou revisão manual registrada).
* `REPRODUCED` exige teste **executado** que falhou antes do patch (e teste de sanidade passando).
* `SECURITY_IMPACT_CONFIRMED` exige `REPRODUCED` **e** confirmação explícita sua.
* `PATCH_VALIDATED` exige BEFORE=FAIL e AFTER=PASS executados.
* Concordância entre agentes ou modelos nunca promove estado. O revisor independente relê o código e rebaixa
  itens cujo trecho mudou, que são comentários, ou que dizem "reproduzido" sem execução registrada.
* Severidade: separa impacto potencial × demonstrado, pré-requisitos, limitações, probabilidade, severidade sugerida
  (na escala do programa) e severidade oficial (sempre "não atribuída" até o programa decidir).

## 7. Relatórios e artefatos

`~/.opensourcepatchhunter/reports/<projeto>/<investigação>/`:

`SECURITY_REPORT_EN.txt`, `SECURITY_REPORT_PT_BR.txt` (Markdown em .txt, 26 seções + pesquisadora/organização),
`ROOT_CAUSE.txt`, `SECURITY_IMPACT.txt`, `REGRESSION_POC.txt`, `SECURITY_FIX.patch`, `TEST_BEFORE.txt`,
`TEST_AFTER.txt`, `TEST_RESULTS.json`, `EVIDENCE.json`, `EVIDENCE_REDACTED.txt`, `DUPLICATE_CHECK.txt`,
`SCOPE_VALIDATION.json`, `PATCH_REWARDS_REVIEW.txt`, `PR_DESCRIPTION.txt`, `COMMIT_MESSAGE.txt`,
`SHA256SUMS.txt`, `AUDIT_TRAIL.json` — **somente** os das atividades realizadas (ex.: sem testes executados, não
existe `TEST_BEFORE.txt`).

## 8. Fluxo recomendado (metodologia Kubernetes)

1. `quero trabalhar com <projeto>` → confira o programa e as regras.
2. `analisa <repo>` → leia `ROOT_CAUSE.txt` e as hipóteses; marque falsos positivos.
3. `desenvolva a correção` → confira `TEST_BEFORE.txt` (FAIL) e `TEST_AFTER.txt` (PASS).
4. `pesquisa se é duplicata` → leia `DUPLICATE_CHECK.txt`.
5. `gere o relatório completo` → revise, ajuste e **você** submete pelo canal oficial (privado primeiro, se o
   programa exigir). No Patch Rewards do Google, lembre do link do patch aceito upstream.

## 9. Interface web (opcional)

`osph serve` → abra o endereço impresso (contém um token que muda a cada execução). Só escuta em 127.0.0.1,
recusa Host estranho (DNS rebinding), aceita upload de arquivo (até 50 MB), tem botões e atalhos Ctrl+P/F8 para
pausar e mostra os relatórios gerados.

## 10. Máquinas com poucos recursos

* Arquivos são lidos um por vez; nada do repositório inteiro fica na memória (Flask inteiro: 0,9 s e ~34 MB).
* Cache incremental em SQLite: reanálise só processa arquivos alterados.
* Arquivos acima de `limits.max_file_bytes` (1 MB) são pulados; no máximo 3.000 sinais ficam guardados.
* Projetos enormes (Chromium, Firefox, Kubernetes) são detectados: a análise segue arquivo a arquivo, a compilação
  completa não é tentada e isso fica registrado nas limitações. Foque um componente: `analisa ~/k8s/pkg/kubelet`.
* Limites do sandbox em `[limits]`: `cpu_seconds`, `memory_mb`, `disk_mb`, `test_timeout_s`, `max_procs`.

## 11. Solução de problemas

* "sandbox: none" em `osph health` → instale `bubblewrap` ou habilite user namespaces
  (`sudo sysctl kernel.unprivileged_userns_clone=1`); sem isso os testes rodam com rlimits mas **sem** isolar a rede,
  e o relatório registra `network_isolated: false`.
* Testes Go sem rede: o sandbox usa `GOPROXY=off`; baixe as dependências antes (`go mod download`) fora do OSPH.
* OCR em português: `sudo apt install tesseract-ocr-por`.
* Provedor "não verificado": rode `/health`; erros de chave aparecem como "chave #N" (a chave nunca é exibida).
