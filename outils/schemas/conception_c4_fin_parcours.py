"""Assistant de pré-consultation : fin du parcours, diagramme dynamique C4 en style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Assistant de pré-consultation · fin du parcours", 1400, 850,
                 name="Fin de parcours")

X0, PAS, W = 20, 172, 160
cols = [
    ("pat", "personne", "Patient", None),
    ("med", "personne", "Médecin", None),
    ("con", "container", "Console médecin", "web"),
    ("api", "container", "API", "Python"),
    ("run", "agent", "Runtime d'agents", "LangGraph"),
    ("pg", "base", "PostgreSQL", "PostgreSQL"),
    ("rel", "container", "Relais d'outbox", "Python"),
    ("gw", "container", "Model gateway", "LiteLLM"),
]
for i, (id, genre, nom, techno) in enumerate(cols):
    x = X0 + i * PAS
    if genre == "personne":
        c4.personne(d, id, x, 80, nom, w=W, h=80, size=14)
    elif genre == "base":
        c4.base(d, id, x, 70, nom, techno, w=W, h=100, size=14)
    else:
        c4.container(d, id, x, 80, nom, techno, agent=(genre == "agent"), w=W, h=80, size=14)
    c4.ligne_de_vie(d, id, 710)

c4.groupe(d, "tx", 700, 282, 360, 82, "Une seule transaction : 3")
c4.groupe(d, "async", 712, 378, 676, 172, "Plus tard, en asynchrone : 4 à 6")

c4.message(d, "m1", "pat", "api", 225, "confirme « oui, le récapitulatif est correct »", "HTTP", n=1)
c4.message(d, "m2", "api", "run", 260, "transmet le tour", n=2, decalage=-2)
c4.message(d, "m3", "run", "pg", 322, "écrit terminee et l'événement", "SQL", n=3, decalage=28)
c4.message(d, "m4", "rel", "pg", 430, "lit l'outbox", "SQL", n=4, reponse=True)
c4.message(d, "m5", "rel", "gw", 475, "demande la synthèse", n=5)
c4.message(d, "m6", "rel", "pg", 525, "écrit la synthèse\net marque traité", "SQL", n=6, decalage=-6)
c4.message(d, "m7", "med", "con", 600, "relit la synthèse", n=7)
c4.message(d, "m8", "con", "api", 640, "enregistre la relecture", "HTTP", n=8)
c4.message(d, "m9", "api", "pg", 680, "écrit summary.reviewed", "SQL", n=9)

d.text("note", 20, 735, 1360, 40,
       "La console ne parle jamais directement à PostgreSQL : elle passe par l'API, comme le front patient. Les noms sont ceux des containers du niveau 2.",
       size=14, italic=True, color="#475569")
c4.legende(d, 20, 795, largeur_case=140)
