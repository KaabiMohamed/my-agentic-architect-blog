"""ACP : checkout session et delegated payment, diagramme dynamique C4 en style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "ACP : checkout session et delegated payment", 1300, 900, name="ACP checkout")

c4.groupe(d, "rails", 640, 92, 640, 700, "Rails du merchant of record : 10 et 11")

c4.personne(d, "b", 40, 120, "Acheteur", w=200, h=80)
c4.systeme(d, "a", 330, 120, "Agent", "surface de conversation", w=220, h=80)
c4.systeme(d, "m", 680, 120, "Marchand", "ACP server, merchant of record", w=240, h=80)
c4.systeme(d, "p", 1010, 120, "PSP du marchand", "expose delegate_payment", externe=True, w=240, h=80)
for e in ("b", "a", "m", "p"):
    c4.ligne_de_vie(d, e, 780)

Y0, PAS = 250, 40
messages = [
    ("a", "m", "create session (items, capabilities)", "ACP", False),
    ("m", "a", "not_ready_for_payment + payment handlers", None, True),
    ("a", "m", "update (adresse, livraison)", "ACP", False),
    ("m", "a", "ready_for_payment, totaux autoritatifs", None, True),
    ("a", "b", "montre le total exact", None, False),
    ("b", "a", "confirme l'achat", None, False),
    ("a", "p", "delegate_payment (carte + allowance)", "ACP", False),
    ("p", "a", "token à usage unique", None, True),
    ("a", "m", "complete (token, Idempotency-Key)", "ACP", False),
    ("m", "p", "autorise avec le token", None, False),
    ("p", "m", "autorisation accordée", None, True),
    ("m", "a", "completed + order", None, True),
    ("m", "a", "émet les webhooks de commande, signés", "ACP", False),
]
for i, (s, t, label, techno, retour) in enumerate(messages):
    c4.message(d, f"m{i + 1}", s, t, Y0 + i * PAS, label, techno, n=i + 1, reponse=retour)

d.text("note", 40, 800, 1220, 44,
       "L'allowance borne le token : usage unique, cette session, ce marchand, un montant maximum, une expiration ; "
       "si le marchand exige 3DS,\nla session passe en authentication_required et le complete porte le résultat d'authentification.",
       size=14, italic=True, color="#475569")
c4.legende(d, 40, 852, largeur_case=170)
