# OpenSource Patch Hunter (OSPH) 1.0

<p align="center"><img src="assets/banner.png" alt="OpenSource Patch Hunter 1.0 — CyberHuntLab" width="900"></p>

**Criadora:** Ana Caroline Lamas · **Marca:** CyberHuntLab
**Categoria:** Open Source Security Research, Application Security, Security Engineering e Patch Rewards.

O OSPH é um agente de terminal que conversa em português, no mesmo jeito de operar do ChatToGitBounty, mas é
especializado em **projetos open source**: encontra o programa oficial correspondente, valida o escopo, analisa o
código, interpreta logs, chega à causa raiz, cria **teste de regressão + patch mínimo** numa cópia isolada, valida
com a metodologia **BEFORE PATCH: FAIL · AFTER PATCH: PASS · REGRESSION SUITE: resultado observado** e gera os
relatórios em Markdown salvos como `.txt` (PT-BR e EN).

É um projeto independente: o ChatToGitBounty continua sendo a sua ferramenta de bug bounty e não foi alterado.


## Instalação (Kali / Debian / Ubuntu / VPS, 4 GB de RAM)

```bash
unzip OpenSource-Patch-Hunter-1.0.zip && cd opensource-patch-hunter
./install.sh                 # cria ~/.local/share/osph-venv e o comando `osph` em ~/.local/bin
# ou, manualmente:
python3 -m venv ~/.venvs/osph && ~/.venvs/osph/bin/pip install . && ~/.venvs/osph/bin/osph
```

Requisitos: Python ≥ 3.11 e `git`. Opcionais (detectados automaticamente): `patch`, `unshare`/`bwrap` (rede
desligada nos testes), `pdftotext` (PDF), `tesseract` (OCR de imagens), `go`/`cargo`/`node` para testes nessas
linguagens. `osph health` mostra o que está disponível.

## Uso em 1 minuto

```bash
osph                      # abre a conversa (o mesmo que `osph chat`)
osph config add-key meta  # opcional: Muse da Meta (dev.meta.ai); ou groq, gemini…
osph config add-key groq  # opcional: chave fica em ~/.opensourcepatchhunter/secrets.toml (chmod 600)
osph config local qwen2.5-coder   # opcional: modelo local (Ollama), sem enviar nada para fora
osph health               # provedores e ferramentas
osph sessions             # sessões salvas
osph resume               # retoma a última sessão/tarefa a partir do checkpoint
osph serve                # interface web local em 127.0.0.1 (opcional)
osph analyze PASTA --allow-tests --patch   # modo não interativo (scripts)
```

Na conversa você fala normalmente: *"analisa essa pasta ~/src/projeto"*, *"vou te mandar o log"*, *"desenvolva a
correção"*, *"pesquisa se é duplicata"*, *"gere o relatório completo"*. Durante uma tarefa, **Ctrl+P** ou **F8**
(ou `/pause`) pausam; enquanto pausado você pode perguntar *"o que você encontrou?"*, *"qual arquivo você está
analisando?"* etc.; *"pode continuar"* retoma do checkpoint.

### Interface web local (opcional, `osph serve`)

![Interface web do OSPH](assets/web-ui.png)

Manual completo: [`docs/MANUAL_PT_BR.md`](docs/MANUAL_PT_BR.md) · Arquitetura: [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md) ·
Limitações: [`docs/LIMITATIONS.md`](docs/LIMITATIONS.md) · Resultados dos testes: [`docs/TEST_RESULTS.md`](docs/TEST_RESULTS.md)

## O que está implementado (e testado)

| Área | Implementação |
|---|---|
| Conversa natural | intenção em PT-BR informal, sem comandos rígidos; modos (CHAT, RESEARCH, SCOPE, REPOSITORY, STATIC, LOG, ROOTCAUSE, POC, PATCH, VALIDATE, DUPLICATE, REPORT, REVIEW, AUTO) escolhidos sozinhos |
| Pausar / conversar / continuar | pausa cooperativa real (ponto seguro + SIGSTOP/SIGCONT em processos filhos), checkpoint em disco, retomada sem recomeçar, inclusive depois de fechar o terminal |
| Pesquisador de programas | catálogo oficial verificado em 2026-12-12 + verificação ao vivo das páginas oficiais (quando autorizada), tipos Bug Bounty / Patch Rewards / Vulnerability Rewards / sem recompensa, checagem do escopo Tier 1 do Patch Rewards |
| Escopo | pipeline ENTRADA → … → RELATÓRIO, registro de repo, organização, branch, SHA, versão, programa, operações permitidas/bloqueadas |
| Análise de código | 13 linguagens + YAML/Dockerfile/GitHub Actions; fluxo fonte→sink em Python (AST); TOCTOU em Go/Python; incremental com cache SQLite; arquivo a arquivo |
| Logs e multimodal | stack traces Python/Go/Java/Node/Rust/ASan correlacionados ao código; PDF, imagens (OCR local ou modelo multimodal), JSON, diff, resultados de teste; nunca finge ter lido |
| Regressão e patch | teste no framework nativo (unittest/pytest, `go test`), BEFORE/AFTER reais no sandbox, correção determinística ou sugerida por IA (sempre validada por teste), diff, compatibilidade, commit message, descrição de PR |
| Zero especulação | 9 estados obrigatórios com transições protegidas por evidência executada; revisor independente que rebaixa o que não se sustenta |
| Duplicatas | histórico git local + GitHub Issues/PRs + GHSA + OSV + NVD, comparando arquivo/função/CWE/sink |
| Relatórios | `SECURITY_REPORT_EN.txt` / `SECURITY_REPORT_PT_BR.txt` com todas as seções pedidas e só os artefatos das atividades realizadas, `SHA256SUMS.txt`, trilha de auditoria |
| Triagem por IA | com provedor configurado (ex.: Muse Spark da Meta), o modelo dá segunda opinião em cada hipótese e reordena a lista — sem nunca promover estado de evidência |
| IA multiprovedor | Meta Model API (Muse), Gemini, Groq, NVIDIA NIM, OpenRouter, Cerebras, SambaNova, Mistral, DeepSeek, OpenAI, Anthropic, Hugging Face, GitHub Models + modelo local; várias chaves, prioridade, failover, rotação em 429, custo, streaming, saúde |
| Segurança operacional | sandbox com rede desligada, rlimits, timeouts, ZIP seguro, redação de segredos, separação dado/instrução, confirmação de operações sensíveis, nada publicado automaticamente |

## Estrutura

```
opensource-patch-hunter/
  osph/  core/ agents/ providers/ multimodal/ research/ scope/ analysis/ evidence/
         regression/ patches/ reports/ security/ sessions/ checkpoints/ tools/ cli/ web/
  tests/ docs/ configs/ examples/ assets/ README.md pyproject.toml install.sh
```

Dados de execução ficam em `~/.opensourcepatchhunter/` (`projects/ sessions/ checkpoints/ cache/ reports/
workspaces/`), ou em `$OSPH_HOME`.

Licença MIT — Ana Caroline Lamas / CyberHuntLab.
