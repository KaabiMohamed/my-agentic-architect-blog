"""Listen to yourself : diagramme dynamique C4."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Listen to yourself", 1420, 800, name="Fiche listen to yourself")

c4.personne(d, "client", 30, 200, "Client", w=170, h=90)

c4.frontiere(d, "svc", 260, 120, 660, 480, "Service de commande")
c4.container(d, "api", 300, 190, "API commande", "application", "valide et publie", w=230, h=100)
c4.base(d, "db", 300, 430, "Base de commandes", "PostgreSQL", w=230, h=120)
c4.container(d, "conso", 650, 440, "Consommateur interne", "application", "met à jour l'état", w=240, h=100, size=14)

c4.container(d, "brk", 1000, 190, "Broker", "Kafka", "journal durable", externe=True, w=220, h=100)
c4.systeme(d, "fact", 1000, 440, "Facturation", externe=True, w=220, h=100)

c4.relation(d, "r1", "client", "api", "passe une\ncommande", "HTTPS", n=1, exit=(1, 0.3), entry=(0, 0.3), pos=(205, 172, 110))
c4.relation(d, "r2", "api", "db", "lit l'état pour valider\n", "SQL, lecture seule", n=2, reponse=True,
            exit=(0.5, 1), entry=(0.5, 0), pos=(425, 335, 200))
c4.relation(d, "r3", "api", "brk", "publie order.placed", "Kafka", n=3, exit=(1, 0.5), entry=(0, 0.5), pos=(590, 212, 240))
c4.relation(d, "r4", "api", "client", "202 « en cours »", n=4, reponse=True, exit=(0, 0.75), entry=(1, 0.75),
            pos=(205, 270, 110))
c4.relation(d, "r5", "conso", "brk", "consomme\norder.placed", "Kafka", n=5, exit=(1, 0.5), entry=(0, 0.85),
            points=[(960, 490), (960, 275)], pos=(830, 372, 120))
c4.relation(d, "r6", "conso", "db", "met à jour\n", "SQL", n=6, exit=(0, 0.5), entry=(1, 0.5), pos=(545, 452, 100))
c4.relation(d, "r7", "fact", "brk", "consomme order.placed", "Kafka", n=7, exit=(0.6, 0), entry=(0.6, 1),
            pos=(1140, 372, 180))

c4.annotation(d, "risque", 290, 615, 400, 56, "✕ l'API n'écrit jamais en base",
              "sinon : dual write entre la base et le broker", genre="risque", legende="Ce que le pattern évite")
c4.annotation(d, "prix", 920, 615, 470, 56, "Prix : entre 3 et 6, la base montre l'ancien état",
              "l'API valide sur un état qui peut être en retard", legende="Prix à payer")

d.text("note", 30, 690, 1360, 30,
       "Une seule écriture, sur le broker. La base n'est écrite que par le consommateur interne, comme n'importe quel abonné : elle peut être en retard, jamais divergente.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 740, largeur_case=150)
