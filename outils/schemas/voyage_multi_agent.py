"""Assistant de voyage multi-agent : diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "Assistant de voyage multi-agent", 1400, 905, name="Voyage multi-agent")

c4.personne(d, "voyageur", 30, 130, "Voyageur", w=180, h=80)
c4.personne(d, "conseiller", 30, 330, "Conseiller", "hors périmètre ou doute", w=180, h=90)

c4.frontiere(d, "assistant", 250, 90, 1145, 515, "Assistant de voyage")
c4.container(d, "router", 300, 125, "Router", "application",
             "classifier, structured output ; le code choisit la route", agent=True, w=200, h=120, size=14)

c4.groupe(d, "agents", 600, 110, 380, 480, "Agents spécialisés : lecture et proposition")
AG = [
    ("search", 150, "Search agent", "options et prix ; lecture seule : search_offers, reprice_offer"),
    ("servicing", 300, "Servicing agent",
     "change, cancel, refund ; lecture seule, sur le dossier : get_booking, quote_change, quote_refund"),
    ("disruption", 450, "Disruption agent",
     "orchestrator-workers : get_flight_status, workers en parallèle (compagnie, partenaires, train)"),
]
for id, y, nom, desc in AG:
    c4.container(d, id, 620, y, nom, "application", desc, agent=True, w=340, h=120, size=14)

c4.container(d, "wf", 1110, 240, "Workflow d'écriture", "application",
             "code, pas de modèle : valide (schéma, droits, politique), reprice (l'offre expire), "
             "fait confirmer, exécute la booking saga (idempotency key, compensation)", w=270, h=200, size=14)

c4.container(d, "evt", 620, 680, "Événements de vol", "Kafka", "dont vol annulé", externe=True, w=340, h=90)

c4.relation(d, "e-v", "voyageur", "router", "envoie un\nmessage", exit=(1, 0.6), entry=(0, (178 - 125) / 120),
            pos=(218, 136, 80))
c4.relation(d, "e-c", "router", "conseiller", "escalade", exit=(0.3, 1), entry=(1, 0.5),
            points=[(360, 375)], pos=(366, 290, 70))
for id, y, nom, _ in AG:
    c4.relation(d, "er-" + id, "router", id, "route :\n" + nom.split()[0].lower(), exit=(1, 0.5), entry=(0, 0.5),
                points=[(530, 185), (530, y + 60)], pos=(535, y + 18, 64))
PROP = {"search": ([(1050, 210), (1050, 270)], (0, 0.15), -36),
        "servicing": ([], (0, 0.6), -36),
        "disruption": ([(1050, 510), (1050, 410)], (0, 0.85), 4)}
for id, y, _, _ in AG:
    pts, entree, dy = PROP[id]
    c4.relation(d, "ep-" + id, id, "wf", "envoie une\nproposition typée", exit=(1, 0.5), entry=entree,
                points=pts, pos=(985, y + 60 + dy, 120))
c4.relation(d, "e-ev", "disruption", "evt", "consomme vol annulé", "Kafka", exit=(0.5, 1), entry=(0.5, 0),
            pos=(800, 625, 220))
c4.relation(d, "e-conf", "wf", "voyageur", "demande la confirmation explicite, hors modèle", exit=(0.5, 0),
            entry=(0.5, 0), points=[(1245, 66), (120, 66)], pos=(700, 44, 360))

d.text("note", 30, 790, 1360, 44,
       "Les trois agents produisent une proposition typée (offre, changement, réacheminement) ; aucun n'a d'outil d'écriture.\n"
       "Seul le workflow écrit dans le system of record, après repricing et confirmation explicite du voyageur.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 855, largeur_case=150)
