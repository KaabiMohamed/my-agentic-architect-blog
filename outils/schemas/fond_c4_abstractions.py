from schemas import Diagram

TYPE_SCHEMA = "conceptuel"

d = Diagram("C4 · quatre abstractions emboîtées", 1080, 520, name="C4 abstractions")

d.box("p", 60, 100, 260, 80, "Personne", kind="humain", sub="un humain qui utilise le système")
d.box("s", 560, 100, 400, 80, "Système logiciel", kind="agent",
      sub="ce qui apporte de la valeur à ses utilisateurs")
d.box("c", 560, 250, 400, 80, "Container", kind="service",
      sub="une application ou un stockage qui s'exécute à part")
d.box("k", 560, 400, 400, 80, "Component", kind="outil",
      sub="un regroupement de code derrière une interface")

d.edge("ps", "p", "s", "utilise", exit=(1, 0.5), entry=(0, 0.5), dashed=True, offset=(0, -14))
d.edge("sc", "s", "c", "est fait de", exit=(0.5, 1), entry=(0.5, 0), offset=(58, 0))
d.edge("ck", "c", "k", "est fait de", exit=(0.5, 1), entry=(0.5, 0), offset=(58, 0))
