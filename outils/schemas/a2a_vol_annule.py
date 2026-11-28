from schemas import Diagram

d = Diagram("Un vol annulé, délégué en A2A", 1080, 720, name="Vol annulé")

d.frame("opaque", 555, 80, 495, 580, "Opaque pour l'assistant", kind="systeme")

acteurs = [
    ("v", 130, "Voyageur", "humain", None),
    ("a", 400, "Assistant", "agent", "A2A client"),
    ("g", 680, "Disruption agent", "agent", "A2A server du distributeur"),
    ("o", 930, "Internal tools", "outil", "MCP · REST"),
]
X = {}
for id, cx, label, kind, sub in acteurs:
    X[id] = cx
    d.box(id, cx - 100, 115, 200, 60, label, kind=kind, sub=sub, size=15)
    d.edge(f"vie-{id}", None, None, p0=(cx, 175), p1=(cx, 640), arrow="none", dashed=True, color="#94a3b8", width=1.2)

messages = [
    ("a", "g", "1 · lit l'Agent Card", False),
    ("a", "g", "2 · SendMessage (PNR)", False),
    ("g", "a", "3 · task : working", True),
    ("g", "o", "4 · availability, pricing, policy", False),
    ("o", "g", "5 · deux options valides", True),
    ("g", "a", "6 · input-required (A ou B)", False),
    ("a", "v", "7 · propose A ou B", False),
    ("v", "a", "8 · choisit A", True),
    ("a", "g", "9 · SendMessage (choix A)", False),
    ("g", "o", "10 · booking, ticketing", False),
    ("g", "a", "11 · completed + artifact (PNR)", True),
]
for i, (s, t, label, retour) in enumerate(messages):
    y = 215 + i * 39
    cle = i == 5
    d.edge(f"m{i + 1}", None, None, label, p0=(X[s], y), p1=(X[t], y), dashed=retour,
           color="#4f46e5" if cle else "#334155", width=2.4 if cle else 1.6, offset=(0, -13), size=13)

d.text("note", 40, 678, 1000, 30,
       "L'assistant ne voit que des task states et un artifact. À l'étape 6, l'agent rend la décision à l'humain (human-in-the-loop).",
       size=14, italic=True, color="#475569")
