"""La boucle d'un agent dans une session : diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Boucle d'un agent dans une session", 1400, 800, name="Agent loop")

c4.personne(d, "user", 30, 100, "Utilisateur", w=170, h=90)

c4.frontiere(d, "session", 220, 60, 1160, 620, "Session : un conteneur", type_="Container")
P = 190
c4.composant(d, "harnais", 240, 100, "Harness", "application", "boucle, historique", w=170, h=90)
c4.composant(d, "modele", 240 + P, 100, "Modèle", "LLM", None, w=170, h=90)
c4.composant(d, "controle", 240 + 2 * P, 100, "Permissions", "application", "modes, règles, hooks", w=170, h=90)
c4.composant(d, "outils", 240 + 3 * P, 100, "Outils locaux", "application", "shell, fichiers", w=170, h=90)
c4.composant(d, "mcp", 240 + 4 * P, 100, "Serveurs MCP", "MCP", "GitHub, Brin…", w=170, h=90)
c4.composant(d, "contexte", 240 + 5 * P, 100, "Contexte", "application", "conversation + résultats", w=170, h=90)

for e in ("user", "harnais", "modele", "controle", "outils", "mcp", "contexte"):
    c4.ligne_de_vie(d, e, 665)

c4.message(d, "m1", "user", "harnais", 240, "envoie un message", n=1)
c4.message(d, "m2", "harnais", "modele", 290, "envoie le contexte", n=2)
c4.message(d, "m3", "modele", "harnais", 340, "renvoie un tool call", n=3, reponse=True)
c4.message(d, "m4", "harnais", "controle", 390, "vérifie le tool call", n=4)
c4.message(d, "m5", "controle", "outils", 440, "exécute en local", n=5)
c4.message(d, "m6", "controle", "mcp", 490, "ou exécute via un serveur MCP", "MCP", n=6)
c4.message(d, "m7", "outils", "contexte", 540, "ajoute le résultat", n=7)
c4.message(d, "m8", "mcp", "contexte", 580, "ajoute le résultat", n=8)
c4.message(d, "m9", "harnais", "contexte", 620, "relit le contexte : on recommence en 2", n=9, reponse=True)
c4.message(d, "m10", "harnais", "user", 650, "renvoie la réponse finale", n=10, reponse=True)

d.text("note", 30, 700, 1360, 24,
       "Le modèle demande, le harness exécute. La boucle s'arrête quand le modèle répond sans tool call.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 745, largeur_case=150)
