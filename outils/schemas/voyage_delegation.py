"""Délégation d'identité dans le cas voyage : diagramme dynamique C4."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "Agir au nom du voyageur : un token plus étroit à chaque hop", 1340, 640,
                 name="Delegation")

c4.systeme(d, "idp", 255, 80, "Identity provider", "OAuth2 / OIDC", externe=True, w=200, h=90)

c4.personne(d, "voyageur", 30, 290, "Voyageur", w=170, h=80)
c4.container(d, "assistant", 270, 280, "Assistant IA", "application", "agit au nom du voyageur", agent=True,
             w=170, h=100)
c4.container(d, "sts", 560, 280, "STS", "application", "Security Token Service, RFC 8693", w=190, h=100)

c4.frontiere(d, "plateforme", 890, 230, 430, 200, "Plateforme de voyage")
c4.container(d, "outil", 915, 280, "Tool « book »", "application", w=160, h=100)
c4.base(d, "systeme", 1150, 270, "Bookings", "application", "system of record", w=160, h=120)

c4.relation(d, "e1", "voyageur", "idp", "se connecte\net consent", "OIDC", n=1,
            exit=(0.5, 0), entry=(0, 0.5), points=[(115, 125)], pos=(124, 84, 125))
c4.relation(d, "e2", "idp", "assistant", "délivre un delegated token\n(aud : assistant ;\nscopes : trips.read, trips.book)",
            "OAuth2", n=2, exit=(0.5, 1), entry=(0.5, 0), pos=(363, 190, 240))
c4.relation(d, "e3", "assistant", "sts", "échange\nle token\n(token exchange)\n", "RFC 8693", n=3,
            exit=(1, 0.5), entry=(0, 0.5), pos=(448, 338, 110))
c4.relation(d, "e4", "sts", "outil", "émet un token\nshort-lived\n(aud : tool « book »,\nscope : trips.book,\nquelques minutes)", n=4,
            exit=(1, 0.5), entry=(0, 0.5), pos=(757, 338, 150))
c4.relation(d, "e5", "outil", "voyageur", "demande une confirmation out-of-band, hors du modèle", "CIBA", n=5,
            exit=(0.5, 1), entry=(0.5, 1), points=[(995, 470), (115, 470)], pos=(330, 474, 500))
c4.relation(d, "e6", "outil", "systeme", "réserve\n(book)", n=6, exit=(1, 0.5), entry=(0, 0.5), pos=(1082, 290, 65))

d.text("note", 30, 540, 1280, 26,
       "Aucun agent ne reçoit le token complet du voyageur. Les guardrails sont dans le code : scopes, audience, confirmation.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 585, largeur_case=150)
