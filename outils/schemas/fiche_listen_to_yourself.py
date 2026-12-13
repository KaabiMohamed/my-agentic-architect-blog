"""Listen to yourself, en diagramme dynamique C4 : éléments typés, frontière du système, relations numérotées."""
from schemas import Diagram

d = Diagram("Listen to yourself · diagramme dynamique C4", 1420, 760, name="Fiche listen to yourself")

d.box("client", 30, 200, 170, 90, "Client", kind="humain", sub="[Personne]")

d.frame("svc", 260, 120, 660, 480, "Service de commande [frontière du système]", kind="systeme")
d.box("api", 300, 190, 230, 100, "API commande", kind="service", sub="[Container : application]\nvalide et publie")
d.box("db", 300, 430, 230, 120, "Base de commandes", kind="donnees", shape="cylinder",
      sub="[Container : base de données]")
d.box("conso", 650, 440, 240, 100, "Consommateur interne", kind="agent", size=14,
      sub="[Container : application]\nmet à jour l'état")

d.box("brk", 1000, 190, 220, 100, "Broker", kind="externe", sub="[Container : Kafka]\njournal durable")
d.box("fact", 1000, 440, 220, 100, "Facturation", kind="externe", sub="[Système logiciel]")

# Relations numérotées : ordre de l'interaction.
d.edge("r1", "client", "api", exit=(1, 0.3), entry=(0, 0.3))
d.text("r1-l", 205, 180, 110, 36, "1. passe une\ncommande [HTTPS]", size=12)
d.edge("r2", "api", "db", exit=(0.5, 1), entry=(0.5, 0), dashed=True)
d.text("r2-l", 425, 340, 200, 36, "2. lit l'état pour valider\n[SQL, lecture seule]", size=12)
d.edge("r3", "api", "brk", exit=(1, 0.5), entry=(0, 0.5))
d.text("r3-l", 600, 212, 200, 20, "3. publie order.placed [Kafka]", size=12)
d.edge("r4", "api", "client", exit=(0, 0.75), entry=(1, 0.75), dashed=True)
d.text("r4-l", 205, 270, 110, 20, "4. 202 « en cours »", size=12)
d.edge("r5", "brk", "conso", exit=(0, 0.85), entry=(1, 0.5), points=[(960, 275), (960, 490)])
d.text("r5-l", 800, 380, 150, 20, "5. livre order.placed", size=12)
d.edge("r6", "conso", "db", exit=(0, 0.5), entry=(1, 0.5))
d.text("r6-l", 545, 455, 100, 36, "6. met à jour\n[SQL]", size=12)
d.edge("r7", "brk", "fact", exit=(0.6, 1), entry=(0.6, 0))
d.text("r7-l", 1140, 380, 170, 20, "7. livre order.placed", size=12)

d.box("risque", 290, 615, 400, 56, "✕ l'API n'écrit jamais en base", kind="risque", size=14,
      sub="sinon : dual write entre la base et le broker")
d.box("prix", 920, 615, 470, 56, "Prix : entre 3 et 6, la base montre l'ancien état", kind="note", size=14,
      sub="l'API valide sur un état qui peut être en retard")

d.text("note", 30, 700, 1360, 40,
       "Une seule écriture, sur le broker. La base n'est écrite que par le consommateur interne, comme n'importe quel abonné : elle peut être en retard, jamais divergente.",
       size=14, italic=True, color="#475569")
