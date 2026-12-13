"""mTLS en production : une plateforme émet et renouvelle. Diagramme de containers C4."""
import c4

TYPE_SCHEMA = "containers"

d = c4.diagramme("containers", "mTLS en production", 1180, 940, name="mTLS en production")

# Racine et plateforme
c4.container(d, "racine", 30, 125, "Root CA", "HSM", "clé offline ; sert quelques fois par an",
             externe=True, w=190, h=105, size=14)
c4.frontiere(d, "plateforme", 350, 80, 765, 200, "Plateforme PKI : Vault PKI, Infisical, AWS Private CA…")
c4.container(d, "emettrice", 370, 130, "Issuing CA", "application", "signe les certificats des services",
             w=170, h=110, size=14)
c4.container(d, "politiques", 555, 130, "Policies", "application", "qui demande quel nom, pour quelle durée",
             w=170, h=110, size=14)
c4.container(d, "inventaire", 740, 130, "Inventory et audit", "application", "alerte avant expiration",
             w=170, h=110, size=14)
c4.container(d, "revocation", 925, 130, "Revocation", "CRL, OCSP", w=170, h=110, size=14)

# Identité fournie par l'infrastructure
c4.systeme(d, "identite", 430, 360, "Workload identity", "Kubernetes service account, IAM role",
           externe=True, w=300, h=84, size=14)

# Service client
c4.frontiere(d, "svc-c", 30, 510, 500, 300, "Service client")
c4.container(d, "agent-c", 50, 560, "Certificate agent", "cert-manager, SPIRE…", "génère la clé, renouvelle bien avant l'expiration",
             w=210, h=100, size=14)
c4.container(d, "app-c", 300, 560, "Application cliente", "application", w=210, h=100, size=14)
c4.base(d, "ks-c", 50, 700, "Keystore", "fichier", "clé générée sur place + certificat short-lived", w=210, h=95, size=14)
c4.base(d, "ts-c", 300, 700, "Truststore", "fichier", "certificat(s) de CA", w=210, h=95, size=14)

# Service serveur
c4.frontiere(d, "svc-s", 615, 510, 500, 300, "Service serveur")
c4.container(d, "app-s", 635, 560, "Application serveur", "application", w=210, h=100, size=14)
c4.container(d, "agent-s", 885, 560, "Certificate agent", "cert-manager, SPIRE…", "génère la clé, renouvelle bien avant l'expiration",
             w=210, h=100, size=14)
c4.base(d, "ts-s", 635, 700, "Truststore", "fichier", "certificat(s) de CA", w=210, h=95, size=14)
c4.base(d, "ks-s", 885, 700, "Keystore", "fichier", "clé générée sur place + certificat short-lived", w=210, h=95, size=14)

# Relations
c4.relation(d, "r-racine", "racine", "emettrice", "signe l'issuing\nCA, puis repasse\noffline",
            exit=(1, 0.5), entry=(0, (177.5 - 130) / 110), pos=(225, 118, 120))

c4.relation(d, "dem-c", "agent-c", "emettrice", "envoie un CSR (clé publique\nseule), reçoit un certificat\nshort-lived", "API",
            exit=(0.3, 0), entry=(0.3, 1), points=[(113, 300), (421, 300)], pos=(120, 308, 240))
c4.relation(d, "dem-s", "agent-s", "emettrice", "envoie un CSR (clé publique\nseule), reçoit un certificat\nshort-lived", "API",
            exit=(0.7, 0), entry=(0.7, 1), points=[(1032, 300), (489, 300)], pos=(790, 308, 240))

c4.relation(d, "id-c", "agent-c", "identite", "prouve sa\nworkload identity", reponse=True,
            exit=(0.75, 0), entry=(0, 0.5), points=[(207.5, 402)], pos=(215, 410, 160))
c4.relation(d, "id-s", "agent-s", "identite", "prouve sa\nworkload identity", reponse=True,
            exit=(0.25, 0), entry=(1, 0.5), points=[(937.5, 402)], pos=(770, 410, 160))

c4.relation(d, "w-c", "agent-c", "ks-c", "écrit clé\net certificat", exit=(0.5, 1), entry=(0.5, 0), pos=(160, 664, 120))
c4.relation(d, "w-s", "agent-s", "ks-s", "écrit clé\net certificat", exit=(0.5, 1), entry=(0.5, 0), pos=(995, 664, 120))

c4.relation(d, "mtls", "app-c", "app-s", "appelle", "mTLS", exit=(1, 0.5), entry=(0, 0.5),
            color="#4f46e5", width=2.4, pos=(520, 576, 110))

d.text("note", 30, 830, 1120, 30,
       "La clé privée ne quitte jamais le service : seule la clé publique part vers la plateforme, qui renvoie un certificat short-lived.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 885, largeur_case=160)
