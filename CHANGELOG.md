# Changelog

## 1.0.0 — 2026-12-12

Reescrita completa como agente conversacional, a partir da especificação "Desenvolvimento Oficial — OSPH 1.0".

- Novo: agente conversacional em PT-BR (intenção sem comandos rígidos), modos automáticos, streaming.
- Novo: tarefas pausáveis de verdade (Ctrl+P / F8 / `/pause`), conversa durante a pausa, retomada por checkpoint
  inclusive após reiniciar (`osph resume`).
- Novo: pesquisador de programas oficiais com catálogo verificado em 2026-12-12 e verificação ao vivo.
- Novo: pipeline de escopo, revisor independente, agente de severidade por escala do programa, duplicatas
  (git, GitHub, GHSA, OSV, NVD), multimodal (PDF, OCR, modelos com visão), 12 provedores de IA + modelo local.
- Novo: geração de teste de regressão nativo, BEFORE/AFTER no sandbox com rede desligada, patch mínimo, diff,
  compatibilidade, commit message e descrição de PR.
- Novo: relatórios `SECURITY_REPORT_EN.txt` / `SECURITY_REPORT_PT_BR.txt` e artefatos só das atividades realizadas.
- Novo: interface de terminal no estilo ChatToGitBounty com identidade própria; interface web local opcional.
- Reaproveitado da versão anterior do OSPH (ZIP enviado): exemplo sintético `examples/synthetic_vuln`, a ideia do
  extrator de ZIP seguro e do validador de patch antes/depois. A versão anterior não foi alterada.
