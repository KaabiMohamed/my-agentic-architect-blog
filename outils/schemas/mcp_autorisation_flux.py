from schemas import Diagram

d = Diagram("Autorisation MCP (transport HTTP) : découverte, OAuth 2.1, appel", 1140, 800, name="Flux d'autorisation MCP")

X = {"user": 120, "client": 400, "server": 720, "as": 1010}
d.box("user", 30, 80, 180, 60, "Utilisateur", kind="humain", sub="navigateur")
d.box("client", 300, 80, 200, 60, "MCP client", kind="agent", sub="harness, client OAuth")
d.box("server", 620, 80, 200, 60, "MCP server", kind="outil", sub="resource server")
d.box("as", 910, 80, 200, 60, "Authorization server", kind="service", size=14, sub="IdP de l'entreprise")
for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 140), p1=(cx, 715), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=kw.pop("offset", (0, -13)), **kw)


d.frame("decouverte", 20, 155, 1100, 215, "Découverte", kind="zone")
d.text("decouverte-tech", 640, 167, 465, 20, "RFC 9728 · RFC 8414", size=12, color="#475569", align="right")
msg("m1", "client", "server", 215, "1 · requête MCP sans token")
msg("m2", "server", "client", 250, "401 · WWW-Authenticate : resource_metadata", dashed=True)
msg("m3", "client", "server", 290, "2 · GET protected resource metadata")
msg("m4", "server", "client", 325, "authorization_servers, scopes_supported", dashed=True)
msg("m5", "client", "as", 360, "3 · GET authorization server metadata", at=0.45)

d.frame("oauth", 20, 385, 1100, 250, "Autorisation · OAuth 2.1, authorization code + PKCE", kind="systeme")
d.text("oauth-tech", 640, 397, 465, 20, "client pré-enregistré, CIMD ou DCR", size=12, color="#4338ca", align="right")
msg("m6", "client", "user", 445, "4 · redirection /authorize")
d.text("m6-detail", 150, 458, 235, 40, "code_challenge (S256)\nresource = URI du MCP server", size=12, color="#475569")
msg("m7", "user", "as", 520, "5 · login et consentement", at=0.05, color="#db2777")
msg("m8", "as", "client", 555, "code (redirect URI)", dashed=True, at=0.45)
msg("m9", "client", "as", 590, "6 · POST /token : code_verifier, resource", at=0.45)
msg("m10", "as", "client", 625, "access token · aud = MCP server", dashed=True, at=0.45, offset=(0, -13))

d.frame("appel", 20, 650, 1100, 80, "Appel", kind="zone")
msg("m11", "client", "server", 700, "7 · tools/call · Authorization: Bearer", color="#4f46e5", width=2.4)

d.text("note", 30, 745, 1090, 50,
       "Le MCP server vérifie signature, audience, expiration et scope de l'outil. Vers ses backends, il n'envoie jamais ce token :\n"
       "il obtient ses propres tokens (token exchange ou client credentials).",
       size=14, italic=True, color="#475569")
