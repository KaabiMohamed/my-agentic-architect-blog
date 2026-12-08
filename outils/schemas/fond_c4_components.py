from schemas import Diagram

d = Diagram("MCP server · C4 niveau 3 : components", 1100, 700, name="C4 components")

d.box("gw", 445, 85, 210, 55, "API gateway", kind="service")
d.frame("mcp", 60, 170, 980, 470, "MCP server · Spring AI", kind="systeme")
d.box("az", 425, 215, 250, 80, "Contrôle d'autorisation", kind="risque", size=14, sub="portée du token délégué")
tools = [("t1", 110, "rechercherOffres", "tool"), ("t2", 430, "verifierPrix", "tool"),
         ("t3", 750, "reserver", "tool · exige une confirmation")]
for id, x, label, sub in tools:
    d.box(id, x, 360, 240, 80, label, kind="outil", size=15, sub=sub)
    d.edge(f"az-{id}", "az", id, exit=(0.5, 1), entry=(0.5, 0))
    d.edge(f"{id}-bus", None, None, p0=(x + 120, 440), p1=(x + 120, 495), arrow="none")
d.edge("bus", None, None, p0=(230, 495), p1=(870, 495), arrow="none")
d.box("cl", 150, 545, 280, 70, "Clients REST", kind="service", size=14, sub="tarification, réservation")
d.box("au", 670, 545, 280, 70, "Journal d'audit", kind="donnees", size=14)
d.edge("b-cl", None, "cl", p0=(290, 495), entry=(0.5, 0))
d.edge("b-au", None, "au", p0=(810, 495), entry=(0.5, 0))
d.edge("gw-az", "gw", "az", exit=(0.5, 1), entry=(0.5, 0))

d.text("note", 40, 660, 1020, 24,
       "Autorisation et audit sont des components transverses : chaque tool passe par eux.",
       size=14, italic=True, color="#475569")
