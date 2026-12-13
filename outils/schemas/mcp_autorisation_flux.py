"""Autorisation MCP (transport HTTP) : découverte, OAuth 2.1, appel. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Autorisation MCP (transport HTTP) : découverte, OAuth 2.1, appel", 1280, 950,
                 name="Flux d'autorisation MCP")

c4.personne(d, "user", 30, 70, "Utilisateur", "navigateur", w=190, h=85)
c4.container(d, "client", 330, 70, "MCP client", "application", "harness, client OAuth", agent=True, w=210, h=85)
c4.container(d, "server", 660, 70, "MCP server", "application", "resource server", w=210, h=85)
c4.container(d, "as", 990, 70, "Authorization server", "application", "IdP de l'entreprise", externe=True, w=230, h=85)
for e in ("user", "client", "server", "as"):
    c4.ligne_de_vie(d, e, 815)

c4.groupe(d, "decouverte", 15, 175, 1250, 225, "Découverte : 1 à 5 · RFC 9728, RFC 8414")
c4.message(d, "m1", "client", "server", 235, "envoie une requête MCP sans token", "HTTP", n=1)
c4.message(d, "m2", "server", "client", 275, "répond 401 · WWW-Authenticate : resource_metadata", n=2, reponse=True)
c4.message(d, "m3", "client", "server", 320, "lit la protected resource metadata (GET)", "HTTP", n=3)
c4.message(d, "m4", "server", "client", 355, "renvoie authorization_servers, scopes_supported", n=4, reponse=True)
c4.message(d, "m5", "client", "as", 390, "lit les authorization server metadata (GET)", "HTTP", n=5, pos=(445, 368, 310))

c4.groupe(d, "oauth", 15, 415, 1250, 285,
          "Autorisation : 6 à 10 · OAuth 2.1, authorization code + PKCE · client pré-enregistré, CIMD ou DCR")
c4.message(d, "m6", "client", "user", 518,
           "redirige vers /authorize :\ncode_challenge (S256),\nresource = URI du MCP server", "HTTP", n=6, pos=(135, 452, 290))
c4.message(d, "m7", "user", "as", 560, "se connecte et consent", "HTTPS", n=7, pos=(775, 538, 320))
c4.message(d, "m8", "as", "client", 600, "renvoie le code (redirect URI)", n=8, reponse=True, pos=(445, 578, 310))
c4.message(d, "m9", "client", "as", 645, "POST /token : code_verifier, resource", "HTTP", n=9, pos=(445, 623, 310))
c4.message(d, "m10", "as", "client", 685, "renvoie l'access token · aud = MCP server", n=10, reponse=True, pos=(445, 663, 310))

c4.groupe(d, "appel", 15, 715, 1250, 90, "Appel : 11")
c4.message(d, "m11", "client", "server", 775, "appelle tools/call · Authorization: Bearer", "HTTP", n=11,
           color="#4f46e5", width=2.4)

d.text("note", 30, 830, 1230, 50,
       "Le MCP server vérifie signature, audience, expiration et scope de l'outil. Vers ses backends, il n'envoie jamais ce token :\n"
       "il obtient ses propres tokens (token exchange ou client credentials).",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 895, largeur_case=170)
