from schemas import Diagram

d = Diagram("ACP : checkout session et delegated payment", 1120, 800, name="ACP checkout")

INDIGO = "#4f46e5"

d.frame("rails", 560, 80, 530, 640, "Rails du marchand : merchant of record", kind="systeme")

acteurs = [
    ("b", 130, "Acheteur", "humain", None),
    ("a", 390, "Agent", "agent", "surface de conversation"),
    ("m", 700, "Marchand", "service", "ACP server"),
    ("p", 960, "PSP du marchand", "externe", "delegate_payment"),
]
X = {}
for id, cx, label, kind, sub in acteurs:
    X[id] = cx
    d.box(id, cx - 105, 115, 210, 60, label, kind=kind, sub=sub, size=15)
    d.edge(f"vie-{id}", None, None, p0=(cx, 175), p1=(cx, 700), arrow="none", dashed=True, color="#94a3b8", width=1.2)

messages = [
    ("a", "m", "1 · create session (items, capabilities)", False, False),
    ("m", "a", "2 · not_ready_for_payment + payment handlers", True, False),
    ("a", "m", "3 · update (adresse, livraison)", False, False),
    ("m", "a", "4 · ready_for_payment, totaux autoritatifs", True, False),
    ("a", "b", "5 · montre le total exact", False, False),
    ("b", "a", "6 · confirme l'achat", True, True),
    ("a", "p", "7 · delegate_payment (carte + allowance)", False, False),
    ("p", "a", "8 · token à usage unique", True, False),
    ("a", "m", "9 · complete (token, Idempotency-Key)", False, True),
    ("m", "p", "10 · autorise avec le token", False, False),
    ("p", "m", "11 · autorisation accordée", True, False),
    ("m", "a", "12 · completed + order", True, False),
    ("m", "a", "13 · webhooks de commande, signés", True, False),
]
for i, (s, t, label, retour, cle) in enumerate(messages):
    y = 215 + i * 37
    d.edge(f"m{i + 1}", None, None, label, p0=(X[s], y), p1=(X[t], y), dashed=retour,
           color=INDIGO if cle else "#334155", width=2.4 if cle else 1.6, offset=(0, -12), size=13)

d.text("note", 40, 735, 1040, 50,
       "L'allowance borne le token : usage unique, cette session, ce marchand, un montant maximum, une expiration.\n"
       "Si le marchand exige 3DS, la session passe en authentication_required et le complete porte le résultat d'authentification.",
       size=14, italic=True, color="#475569")
