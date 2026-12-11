from schemas import Diagram

d = Diagram("Assistant de pré-consultation · C4 niveau 2 : containers", 1120, 750, name="C4 containers pré-consultation")

d.box("patient", 30, 260, 130, 70, "Patient", kind="humain")
d.box("cabinet", 30, 432.5, 130, 70, "Secrétariat", kind="humain")
d.box("medecin", 30, 570, 130, 70, "Médecin", kind="humain")
d.frame("systeme", 190, 80, 710, 600, "Assistant de pré-consultation", kind="systeme")

d.box("interface", 215, 250, 150, 90, "Interface patient", kind="service", size=15, sub="web ou app\ndu cabinet")
d.box("app", 395, 250, 170, 90, "Service de\npré-consultation", kind="agent", size=15, sub="cas d'usage, domaine")
d.box("graphe", 595, 250, 180, 90, "Graphe du tour", kind="agent", size=15, sub="LangGraph : guards,\nextraction, rédaction")
d.box("registre", 595, 115, 180, 70, "Prompt registry", kind="outil", size=15, sub="Jinja2, versionné")
d.box("postgres", 395, 420, 170, 95, "PostgreSQL", kind="donnees", shape="cylinder", size=15,
      sub="agrégat, checkpoints,\noutbox")
d.box("gateway", 595, 430, 180, 80, "Model gateway", kind="service", size=15, sub="LiteLLM,\nstructured outputs")
d.box("relais", 215, 427.5, 150, 80, "Relais outbox", kind="service", size=15, sub="synthèse, notification,\npurge")
d.box("console", 395, 570, 170, 70, "Console médecin", kind="service", size=15, sub="synthèse, relecture")
d.box("observabilite", 595, 570, 280, 70, "Observabilité", kind="note", size=15,
      sub="traces, coût, latence ; événements\nsans texte du patient")
d.box("llm", 940, 430, 160, 80, "Modèle de langage", kind="externe", size=14, sub="open-weight en local\nou API")

d.edge("p-i", "patient", "interface", "HTTPS", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("i-a", "interface", "app", exit=(1, 0.5), entry=(0, 0.5))
d.edge("a-g", "app", "graphe", exit=(1, 0.5), entry=(0, 0.5))
d.edge("g-r", "graphe", "registre", exit=(0.5, 0), entry=(0.5, 1))
d.edge("a-p", "app", "postgres", "même transaction", exit=(0.5, 1), entry=(0.5, 0), offset=(0, 0))
d.edge("g-gw", "graphe", "gateway", exit=(0.5, 1), entry=(0.5, 0))
d.edge("gw-llm", "gateway", "llm", exit=(1, 0.5), entry=(0, 0.5))
d.edge("p-r", "postgres", "relais", exit=(0, 0.5), entry=(1, 0.5))
d.edge("r-c", "relais", "cabinet", "notifie", exit=(0, 0.5), entry=(1, 0.5), offset=(0, -14))
d.edge("c-a", "console", "app", "API", exit=(1, 0.5), entry=(1, 0.8), points=[(582, 605), (582, 322)], at=0.1, offset=(22, 0))
d.edge("m-c", "medecin", "console", exit=(1, 0.5), entry=(0, 0.5))

d.text("note", 40, 705, 1060, 30,
       "Le code possède le parcours ; le modèle ne fait que proposer. Les réactions passent par l'outbox, de façon idempotente.",
       size=14, italic=True, color="#475569")
