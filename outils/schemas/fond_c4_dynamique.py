from schemas import Diagram

d = Diagram("C4 dynamique · réservation par un agent", 1160, 650, name="C4 dynamique")

X = {"a": 110, "gw": 360, "m": 590, "p": 820, "b": 1050}
heads = [("a", "Assistant IA", "externe"), ("gw", "API gateway", "service"), ("m", "MCP server", "agent"),
         ("p", "Tarification", "service"), ("b", "Réservation", "service")]
for k, label, kind in heads:
    d.box(k, X[k] - 90, 80, 180, 54, label, kind=kind, size=15)
    d.edge(f"vie-{k}", None, None, p0=(X[k], 134), p1=(X[k], 580), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    dy = -13 - 8 * label.count("\n")
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, dy), **kw)


msgs = [
    ("a", "gw", "1 · tool call reserver(offreId)\n+ token délégué", False),
    ("gw", "m", "2 · token validé, quotas OK", False),
    ("m", "p", "3 · le prix est-il toujours valable ?", False),
    ("p", "m", "4 · oui, valable 15 min", True),
    ("m", "a", "5 · confirmation requise : récapitulatif", True),
    ("a", "m", "6 · le voyageur a confirmé", False),
    ("m", "b", "7 · créer la réservation", False),
    ("b", "m", "8 · PNR créé", True),
    ("m", "a", "9 · référence de réservation", True),
]
for i, (s, t, label, dashed) in enumerate(msgs):
    msg(f"m{i + 1}", s, t, 195 + i * 45, label, dashed=dashed, size=12)

d.text("note", 40, 600, 1080, 24,
       "Le prix est revalidé avant la confirmation du voyageur ; la réservation n'est créée qu'après.",
       size=14, italic=True, color="#475569")
