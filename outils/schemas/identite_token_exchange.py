from schemas import Diagram

d = Diagram("Token exchange : une audience et un scope plus étroits à chaque saut", 1180, 650, name="Token exchange")

# Serveur d'autorisation (IdP + STS)
d.box("as", 300, 85, 460, 72, "Authorization server", kind="externe", size=15,
      sub="IdP (OAuth 2.1 / OIDC) + STS (RFC 8693)")

# Chaîne
d.box("voyageur", 40, 280, 150, 70, "Voyageur", kind="humain", sub="sub = u-123")
d.box("assistant", 280, 280, 170, 70, "Assistant IA", kind="agent", sub="client OAuth")
d.frame("plateforme", 530, 235, 620, 160, "Plateforme de voyage", kind="systeme")
d.box("mcp", 560, 280, 190, 70, "MCP server voyage", kind="outil", size=14, sub="workload : mcp-voyage")
d.box("booking", 900, 280, 200, 70, "Booking API", kind="service", sub="system of record")
d.box("gds", 900, 450, 200, 64, "GDS / NDC", kind="externe", sub="credentials de la plateforme")

d.edge("e1", "voyageur", "as", "1 · login, consent", exit=(0.5, 0), entry=(0, 0.5), points=[(115, 121)], at=0.35)
d.edge("e2", "as", "assistant", "2 · T1", exit=(65 / 460, 1), entry=(0.5, 0), offset=(30, 0))
d.edge("e3", "assistant", "mcp", "3 · tools/call", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e4", "mcp", "as", "4 · exchange", exit=(70 / 190, 0), entry=(330 / 460, 1), offset=(-52, 0))
d.edge("e5", "as", "mcp", "5 · T2", exit=(380 / 460, 1), entry=(120 / 190, 0), offset=(32, 0))
d.edge("e6", "mcp", "booking", "6 · book", exit=(1, 0.5), entry=(0, 0.5), offset=(0, -14))
d.edge("e7", "booking", "gds", "7", exit=(0.5, 1), entry=(0.5, 0), offset=(14, 0))

# Les tokens
d.box("t1", 330, 440, 270, 100, "T1 · access token", kind="note", size=14,
      sub="aud : https://mcp.voyage.example\nscope : trips.read trips.book\nsub : u-123 · client_id : assistant\nexp : quelques minutes")
d.box("t2", 630, 440, 240, 100, "T2 · après exchange", kind="note", size=14,
      sub="aud : booking-api\nscope : trips.book\nsub : u-123 · act.sub : mcp-voyage\nexp : quelques minutes")
d.edge("c1", "t1", None, None, exit=(0.5, 0), p1=(495, 316), points=[(465, 420), (495, 420)], dashed=True, arrow="none", color="#ca8a04")
d.edge("c2", "t2", None, None, exit=(0.5, 0), p1=(825, 316), points=[(750, 420), (825, 420)], dashed=True, arrow="none", color="#ca8a04")

d.text("ex", 40, 560, 280, 60, "exchange : subject_token = T1\nactor_token = identité du workload\nresource = booking-api",
       size=12, color="#475569")
d.text("note", 330, 590, 820, 40,
       "T1 ne quitte jamais le MCP server. Le backend voit le voyageur (sub) et l'acteur (act), pas le token d'origine.",
       size=14, italic=True, color="#475569")
