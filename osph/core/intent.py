"""Natural-language intent understanding for informal Brazilian Portuguese (and
some English). Deterministic rules first (work offline); the conversational agent
may ask a model only for open-ended chat. Users never need to memorise modes."""
from __future__ import annotations

import re
from dataclasses import dataclass, field

from .util import norm

MODES = {
    "greet": "CHAT", "thanks": "CHAT", "help": "CHAT", "chat": "CHAT", "bye": "CHAT",
    "research_programs": "RESEARCH", "choose_project": "SCOPE", "scope": "SCOPE",
    "analyze": "REPOSITORY", "static": "STATIC", "log_incoming": "LOG", "log": "LOG",
    "rootcause": "ROOTCAUSE", "regression": "POC", "develop_patch": "PATCH", "validate": "VALIDATE",
    "validate_patch": "VALIDATE", "duplicate_check": "DUPLICATE", "report": "REPORT", "review": "REVIEW",
    "auto": "AUTO", "impact": "VALIDATE",
}


@dataclass
class Intent:
    name: str
    text: str
    entities: dict = field(default_factory=dict)

    @property
    def mode(self) -> str:
        return MODES.get(self.name, "CHAT")


R = lambda p: re.compile(p)  # noqa: E731
RULES: list[tuple[str, re.Pattern]] = [
    ("confirm_yes", R(r"^(sim|s|pode|ok|okay|claro|isso|yes|y|manda ver|autorizo|confirmo|bora|vai)[.! ]*$")),
    ("confirm_no", R(r"^(nao|n|no|negativo|cancela|deixa|melhor nao)[.! ]*$")),
    ("affirm", R(r"^(exatamente|isso( mesmo| ai)?|pode (fazer|por|botar|seguir|comecar|mandar|ser)( tudo| isso)?|"
                  r"faz(e|er)? (tudo|isso)|faca (tudo|isso)|manda( ver| bala)?|pode por tudo|tudo|quero tudo|"
                  r"(sim|ok),? (pode|faz|quero|manda).*|por favor|perfeito|beleza|bora)[.! ]*$")),
    ("report", R(r"^(?=.*\brelatori)(?=.*\b(ger|cri|fa[zc]|escrev|mont|prepar|export|coloc|salv|bot|poe|por|quero|"
                 r"preciso|mand|junt)\w*)")),
    ("impact", R(r"(demonstr|prov|mostr|comprov)\w* (o |a )?(impacto|exploracao|exploit)|qual (e )?o impacto")),
    ("pause", R(r"^/?(pausa|pause|pausar|para um pouco|espera( ai)?|segura( ai)?|da um tempo)\b")),
    ("resume", R(r"^(/resume|pode continuar|continua|continue|continuar|retoma|retomar|segue|seguir|pode seguir|"
                 r"prossiga|prosseguir|volta (a|pra) (analise|pesquisa)|bora continuar|manda bala)\b")),
    ("stop", R(r"^(/stop|para tudo|cancela (a )?(tarefa|analise|pesquisa)|interromp|aborta|stop)\b")),
    ("greet", R(r"^(oi+|ola|ola+|oie|bom dia|boa tarde|boa noite|hey|e ai|eai|hello|hi|salve)\b[\w ,!?.]{0,30}$")),
    ("thanks", R(r"\b(obrigad[oa]|valeu|vlw|thanks|brigad[oa])\b")),
    ("bye", R(r"^(tchau|ate mais|ate logo|falou|bye|sair)\b")),
    ("help", R(r"^(/help|ajuda|help|o que (voce|vc) (faz|sabe fazer|pode fazer)|como (funciona|usar|te uso))")),
    ("grant", R(r"\b(autorizo|pode (executar|rodar|usar|consultar|clonar|enviar)|libero|permito)\b")),
    ("confirm_impact", R(r"\bconfirmo (o )?impacto\b")),
    ("false_positive", R(r"\b(falso positivo|false positive)\b")),
    ("q_progress", R(r"(quanto (ja )?(foi|da analise|falta|concluiu)|progresso|porcentagem|percentual|quanto ja)")),
    ("q_current_file", R(r"(qual|que) arquivo|analisando agora|onde (voce|vc) (esta|ta)|em que (parte|etapa)")),
    ("q_rootcause", R(r"causa raiz|qual (foi|e) a causa|por ?que (isso )?acontece|origem do (problema|bug)")),
    ("q_severity", R(r"severidade|quao grave|e grave|gravidade|criticidade|e critic")),
    ("q_fix_exists", R(r"(existe|tem|ha|ja tem) (uma |alguma )?(correcao|patch|fix|solucao)")),
    ("q_evidence", R(r"(quais|que|tem) (as )?(evidencias|provas)|evidencias (voce|vc) (tem|possui)")),
    ("duplicate_check", R(r"(pesquis|verific|procur|checa|busca)\w* (se )?(.{0,20})?(duplicat|ja foi reportad|ja reportaram)")),
    ("q_duplicate", R(r"duplicat|ja foi reportad|alguem ja reportou|ja reportaram")),
    ("q_findings", R(r"(o que|oq|que) (voce |vc )?(encontrou|achou)|achou (algo|alguma)|resultados?\b|achados|"
                     r"quais (vulnerabilidades|problemas)|encontrou (algo|alguma)")),
    ("status", R(r"^/?status\b|como (esta|ta) (a )?(analise|pesquisa|tarefa)|^como (esta|ta)\??$")),
    ("log_incoming", R(r"(vou|vo|deixa eu) (te )?(mandar|enviar|colar|passar) (o |um |os )?logs?|segue o log|"
                       r"vou te mandar")),
    ("research_programs", R(r"(pesquis|procur|busc|encontr|list|quais|que|mostra|me (fala|diz)).{0,40}"
                            r"(empresas?|programas?|recompens|bounty|patch rewards?|pagam|paga(m)? por)")),
    ("choose_project", R(r"(quero|vamos|bora|gostaria de|preciso) (trabalhar|pesquisar|focar|mexer|investigar|atuar)"
                         r" (com|no|na|em|o|a)\s+(?P<proj>[\w .\-/]+)")),
    ("validate_patch", R(r"(valid|test)\w* (esse|este|o|meu) (patch|diff)")),
    ("develop_patch", R(r"(desenvolv|cri|ger|faz|faca|escrev|prepar|propo|implement)\w* (a |uma |o |um )?"
                        r"(correcao|patch|fix|conserto)|corrig(e|ir|a) (isso|a vulnerabilidade|o problema|o bug)")),
    ("regression", R(r"teste de regressao|(cria|gera|faz)\w* (a |uma )?poc|reproduz|reproducao")),
    ("validate", R(r"(valid|confer|checa)\w* (as )?(evidencias|testes|o patch|a correcao)|roda(r)? os testes")),
    ("report", R(r"(ger|cri|faz|faca|escrev|mont|prepar|export)\w* (o |um |a )?(relatorio|report|documentacao)")),
    ("triage", R(r"triag|(segunda|outra) opiniao da ia|(ia|muse|modelo) (avali|revis|analis)|usa (a )?ia")),
    ("review", R(r"revis(ao|a|e) independente|segunda opiniao|revisa(r)? (as )?evidencias|revisor")),
    ("rootcause", R(r"(identific|ache|encontr|descobr)\w* (a )?causa raiz")),
    ("analyze", R(r"\b(analis|audit|examin|escane|investig|revis|olha|verific|inspecion|clon)\w*\b")),
]


def detect(text: str) -> Intent:
    t = norm(text)
    if not t:
        return Intent("chat", text)
    if t.startswith("/"):
        cmd = t.split()[0]
        mapping = {"/pause": "pause", "/resume": "resume", "/stop": "stop", "/status": "status",
                   "/help": "help", "/tasks": "tasks", "/checkpoint": "checkpoint"}
        if cmd in mapping:
            return Intent(mapping[cmd], text)
    for name, rx in RULES:
        m = rx.search(t)
        if m:
            ent = {k: v.strip() for k, v in m.groupdict().items() if v}
            if "proj" in ent:   # recover original capitalisation
                mm = re.search(re.escape(ent["proj"]).replace("\\ ", r"\s+"), text, re.I)
                ent["proj"] = mm.group(0) if mm else ent["proj"]
            if name == "grant":
                ent["what"] = [k for k, rx2 in (
                    ("local_tests", r"test|execut|rodar"), ("network_research", r"rede|internet|pesquisa online|consult|online|sites?"),
                    ("external_ai", r"\bia\b|modelo|provedor|enviar"), ("clone", r"clon")) if re.search(rx2, t)]
            if name == "false_positive":
                fid = re.search(r"\b(f[0-9a-f]{12})\b", t)
                if fid:
                    ent["finding"] = fid.group(1).upper()
            return Intent(name, text, ent)
    if len(t.split()) >= 3 and re.search(r"\?$", text.strip()):
        return Intent("chat", text)
    return Intent("chat", text)
