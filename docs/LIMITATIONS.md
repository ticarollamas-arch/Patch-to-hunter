# Limitações conhecidas (registradas explicitamente)

1. **ChatToGitBounty local:** o projeto não veio no ZIP; a referência foi o repositório público no GitHub, clonado
   somente leitura. Se a sua cópia local tiver diferenças não publicadas, elas não foram consideradas.
2. **FN + P:** a tecla Fn geralmente não chega ao sistema operacional. Ctrl+P e F8 funcionam; `osph keys` permite
   mapear Fn+P se o seu teclado emitir alguma sequência.
3. **Fluxo de dados completo só em Python.** As outras 12 linguagens usam regras por linha + verificações
   multi-linha (TOCTOU) e índice de símbolos por regex. Tree-sitter não é usado (evitar dependências pesadas em
   máquinas de 4 GB); a arquitetura permite plugá-lo em `analysis/engine.py`.
4. **Geração automática de testes de regressão:** Python (path traversal, injeção de comando, eval/exec, pickle) e
   Go (path traversal com assinatura `func(base, name string) ([]byte|string, error)`). Fora disso o OSPH entrega
   template e marca BEFORE/AFTER como NOT RUN — ou usa IA, se autorizada, sempre validando por execução.
5. **Correções determinísticas:** confinamento de caminho em Python, `yaml.safe_load`, `verify=True`, permissões
   0777/0666 em Go. Demais classes dependem de IA (opcional) ou da pesquisadora.
6. **Sandbox é de nível de sistema operacional** (namespaces de rede + rlimits + ambiente mínimo + cópia isolada),
   não uma VM. Código desconhecido de origem não confiável deve rodar em VM descartável. Sem `unshare`/`bwrap`
   funcionais a rede não é isolada e isso fica registrado em cada resultado (`network_isolated: false`).
7. **Limite de memória (RLIMIT_AS)** não é aplicado a Go/Node/Java/Cargo/.NET (esses runtimes reservam muito espaço
   de endereço); o relatório indica quando o limite não foi aplicado.
8. **Pesquisa ao vivo de programas** extrai trechos das páginas oficiais (escopo, recompensa, IA, divulgação,
   sinais de pausa); páginas montadas só por JavaScript podem vir vazias — nesse caso o OSPH diz que não verificou.
   O catálogo base foi verificado em 2026-12-12 e inclui avisos encontrados nessa data (pausa de relatórios de
   produto no Google OSS VRP desde out/2026; programa web da Mozilla pausado até o 1º tri/2027; IBB pausado desde
   27/03/2026). Esses status mudam: reverifique antes de submeter.
9. **Pesquisa de duplicatas** depende das APIs públicas (limites de taxa sem `GITHUB_TOKEN`). NVD pode demorar;
   falhas aparecem como "fonte não executada". Reportes privados nunca podem ser descartados.
10. **Provedores de IA:** a integração foi testada contra servidores HTTP locais que imitam as APIs (OpenAI-compatível
    com streaming SSE, erros 429/503, rotação de chaves). Não houve chamada real a nenhum provedor nesta máquina
    (sem chaves). As URLs base são configuráveis porque os provedores mudam.
11. **Muse (Meta):** a API do Muse Spark é paga (com créditos iniciais) e estava em prévia pública; confirme em
    dev.meta.ai se a sua conta/região tem acesso. A versão local (Muse Glimmer, 30B, arquivo Q4 de ~17 GB) não roda
    numa máquina de 4 GB de RAM. A triagem por IA é opinião: pode errar nos dois sentidos e nunca substitui teste.
12. **Visão computacional:** imagens são lidas por OCR local (tesseract) ou por modelo multimodal autorizado. Se o
    modelo não aceitar imagem, o OSPH informa.
13. **Compilação de projetos enormes** (Chromium/Firefox/Kubernetes) não é tentada em máquina de 4 GB; a análise é por
    arquivo e o limite fica registrado no relatório.
14. **Interface web** usa a biblioteca padrão (não FastAPI) para não exigir dependências extras; streaming na web é
    por long-polling de eventos.
15. **Windows** não foi alvo (pausa por SIGSTOP e sandbox dependem de Linux). Funciona em Kali/Debian/Ubuntu/VPS.
