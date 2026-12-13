"""Structured output : un appel, une réparation au plus. Diagramme dynamique C4 (composants), style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Structured output : un appel, une réparation au plus", 1400, 935,
                 name="Appel structuré")

c4.composant(d, "uc", 60, 100, "Cas d'usage", "application", "appelle un port", w=220, h=90)
c4.composant(d, "ad", 450, 100, "Adaptateur", "application", "schéma unique", w=220, h=90)
c4.container(d, "m", 960, 100, "Modèle", "LLM", "via la passerelle LLM", agent=True, w=240, h=90)

c4.groupe(d, "rep", 20, 450, 1360, 175, "Sinon : une seule réparation : 6 à 8")
c4.groupe(d, "deg", 20, 640, 1360, 135, "Second échec : chemin dégradé du port appelant : 9 et 10")

for e in ("uc", "ad", "m"):
    c4.ligne_de_vie(d, e, 775)

c4.message(d, "m1", "uc", "ad", 230, "demande (port)", n=1)
c4.message(d, "m2", "ad", "m", 280, "envoie messages + schéma strict", n=2)
c4.message(d, "m3", "m", "ad", 330, "renvoie la sortie JSON", n=3, reponse=True)
c4.message(d, "m4", "ad", "ad", 350, "revalide localement :\nmême schéma, bornes comprises", n=4)
c4.message(d, "m5", "ad", "uc", 425, "si valide : renvoie l'objet typé", n=5, reponse=True)

c4.message(d, "m6", "ad", "m", 510, "renvoie sortie fautive + erreur, « corrige »", n=6)
c4.message(d, "m7", "m", "ad", 555, "renvoie une nouvelle sortie", n=7, reponse=True)
c4.message(d, "m8", "ad", "ad", 575, "revalide (si valide : comme 5)", n=8)

c4.message(d, "m9", "ad", "uc", 700, "lève l'erreur « sortie invalide »", n=9)
c4.message(d, "m10", "uc", "uc", 725, "applique le chemin dégradé\nde son port", n=10)

c4.annotation(d, "degrade", 30, 800, 660, 62, "Prix d'un second échec (10) : le chemin dégradé du port",
              "extraction : slots perdus · guard : échec fermé · rédaction : réponse de repli fixe")
c4.annotation(d, "prix", 720, 800, 660, 62, "Prix : une réparation double la latence",
              "chaque appel est mesuré : latence, tokens, version du schéma, nombre de réparations")

c4.legende(d, 30, 885, largeur_case=150)
