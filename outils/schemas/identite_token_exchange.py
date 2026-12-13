"""Token exchange : une audience et un scope plus étroits à chaque saut. Diagramme dynamique C4."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Token exchange, une audience et un scope plus étroits à chaque saut", 1300, 855,
                 name="Token exchange")

# Serveur d'autorisation (IdP + STS)
c4.container(d, "as", 330, 75, "Authorization server", "OAuth 2.1, OIDC",
             "IdP et STS (token exchange, RFC 8693)", externe=True, w=480, h=95)

# Chaîne
c4.personne(d, "voyageur", 30, 320, "Voyageur", "sub = u-123", w=160, h=90)
c4.container(d, "assistant", 290, 320, "Assistant IA", "application", "client OAuth", agent=True, w=190, h=95)
c4.frontiere(d, "plateforme", 560, 270, 710, 180, "Plateforme de voyage")
c4.container(d, "mcp", 590, 320, "MCP server voyage", "application", "workload : mcp-voyage", w=220, h=95, size=14)
c4.container(d, "booking", 1010, 320, "Booking API", "application", "system of record", w=230, h=95)
c4.systeme(d, "gds", 1010, 520, "GDS / NDC", externe=True, w=230, h=75)

c4.relation(d, "e1", "voyageur", "as", "se connecte et consent", n=1,
            exit=(0.5, 0), entry=(0, 0.5), points=[(110, 122.5)], pos=(120, 96, 200))
c4.relation(d, "e2", "as", "assistant", "délivre T1", n=2, reponse=True,
            exit=(55 / 480, 1), entry=(0.5, 0), pos=(392, 235, 110))
c4.relation(d, "e3", "assistant", "mcp", "tools/call\navec T1", "MCP", n=3,
            exit=(1, 0.5), entry=(0, 0.5), pos=(487, 325, 100))
c4.relation(d, "e4", "mcp", "as", "échange T1\ncontre T2", "RFC 8693", n=4,
            exit=(0.3, 0), entry=(326 / 480, 1), pos=(560, 196, 100))
c4.relation(d, "e5", "as", "mcp", "renvoie T2", n=5, reponse=True,
            exit=(446 / 480, 1), entry=(186 / 220, 0), pos=(786, 235, 120))
c4.relation(d, "e6", "mcp", "booking", "réserve avec T2", n=6,
            exit=(1, 0.5), entry=(0, 0.5), pos=(830, 340, 160))
c4.relation(d, "e7", "booking", "gds", "réserve avec\nles credentials\nde la plateforme", n=7,
            exit=(0.5, 1), entry=(0.5, 0), pos=(1135, 455, 150))

# Les tokens et la requête d'échange
c4.annotation(d, "t1", 30, 625, 330, 110, "T1 · access token (2 et 3)",
              "aud : https://mcp.voyage.example\nscope : trips.read trips.book\nsub : u-123 · client_id : assistant\nexp : quelques minutes")
c4.annotation(d, "ex", 390, 625, 330, 110, "Requête d'échange (4)",
              "subject_token = T1\nactor_token = identité du workload\nresource = booking-api")
c4.annotation(d, "t2", 750, 625, 330, 110, "T2 · après exchange (5 et 6)",
              "aud : booking-api\nscope : trips.book\nsub : u-123 · act.sub : mcp-voyage\nexp : quelques minutes")

d.text("note", 30, 755, 1240, 30,
       "T1 ne quitte jamais le MCP server. Le backend voit le voyageur (sub) et l'acteur (act), pas le token d'origine.",
       size=14, italic=True, color="#475569")
c4.libelle_legende(d, "note", "Tokens et échange")
c4.legende(d, 30, 805, largeur_case=150)
# c4.legende nomme « Prix à payer » toute annotation de genre note : ici, ce sont les contenus des tokens.
