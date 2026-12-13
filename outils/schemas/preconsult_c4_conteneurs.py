"""Assistant de pré-consultation : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Assistant de pré-consultation", 1360, 900, name="C4 containers pré-consultation")

c4.personne(d, "patient", 30, 270, "Patient", w=140, h=70)
c4.personne(d, "cabinet", 30, 470, "Secrétariat", w=140, h=70)
c4.personne(d, "medecin", 30, 620, "Médecin", w=140, h=70)

c4.frontiere(d, "systeme", 210, 70, 860, 650, "Assistant de pré-consultation")
c4.container(d, "registre", 840, 100, "Prompt registry", "Jinja2", "templates versionnés", w=200, h=90)
c4.container(d, "interface", 240, 250, "Interface patient", "application", "web ou app du cabinet", w=180, h=110)
c4.container(d, "app", 530, 250, "Service de pré-consultation", "application", "cas d'usage, domaine",
             w=200, h=110, size=14)
c4.container(d, "graphe", 840, 250, "Graphe du tour", "LangGraph", "guards, extraction, rédaction",
             agent=True, w=200, h=110)
c4.container(d, "relais", 240, 450, "Relais outbox", "application", "synthèse, notification, purge", w=180, h=110)
c4.base(d, "postgres", 530, 440, "Base de pré-consultation", "PostgreSQL", "agrégat, checkpoints, outbox",
        w=200, h=130, size=14)
c4.container(d, "gateway", 840, 450, "Model gateway", "LiteLLM", "structured outputs", w=200, h=110)
c4.container(d, "console", 530, 610, "Console médecin", "application", "synthèse, relecture", w=200, h=90)

c4.systeme(d, "llm", 1130, 450, "Modèle de langage", "open-weight en local ou API", externe=True, w=200, h=110)

c4.relation(d, "p-i", "patient", "interface", "converse\n", "HTTPS", exit=(1, 0.5), entry=(0, 0.5),
            pos=(172, 262, 70))
c4.relation(d, "i-a", "interface", "app", "envoie les\nmessages", "API", exit=(1, 0.5), entry=(0, 0.5),
            pos=(426, 252, 105))
c4.relation(d, "a-g", "app", "graphe", "lance\nle tour", exit=(1, 0.5), entry=(0, 0.5), pos=(745, 262, 90))
c4.relation(d, "g-r", "graphe", "registre", "charge\nles prompts", exit=(0.5, 0), entry=(0.5, 1),
            pos=(948, 198, 110))
c4.relation(d, "a-p", "app", "postgres", "écrit l'agrégat et ses\névénements, même\ntransaction", "SQL",
            exit=(0.5, 1), entry=(0.5, 0), pos=(470, 362, 150))
c4.relation(d, "g-gw", "graphe", "gateway", "demande extraction,\nrédaction, guards", exit=(0.5, 1), entry=(0.5, 0),
            pos=(948, 372, 120))
c4.relation(d, "gw-llm", "gateway", "llm", "appelle\nle modèle", exit=(1, 0.5), entry=(0, 0.5), pos=(1046, 462, 85))
c4.relation(d, "r-p", "relais", "postgres", "lit l'outbox\n", "SQL", reponse=True, exit=(1, 0.5), entry=(0, 0.5),
            pos=(428, 462, 100))
c4.relation(d, "r-c", "relais", "cabinet", "notifie", exit=(0, 0.5), entry=(1, 0.5), pos=(176, 482, 60))
c4.relation(d, "m-c", "medecin", "console", "relit la synthèse", exit=(1, 0.5), entry=(0, 0.5),
            pos=(240, 632, 240))
c4.relation(d, "c-a", "console", "app", "demande la synthèse,\nenregistre la relecture", "API",
            exit=(1, 0.5), entry=(1, 0.8), points=[(780, 655), (780, 338)], pos=(790, 600, 200))

c4.annotation(d, "obs", 530, 740, 540, 56, "Observabilité : traces, coût, latence",
              "événements sans texte du patient")

d.text("note", 30, 815, 1300, 30,
       "Le code possède le parcours ; le modèle ne fait que proposer. Les réactions passent par l'outbox, de façon idempotente.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 855, largeur_case=150)
