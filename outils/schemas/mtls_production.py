from schemas import Diagram

d = Diagram("mTLS en production : une plateforme émet et renouvelle", 1080, 770, name="mTLS en production")

# Racine et plateforme
d.box("racine", 40, 135, 220, 80, "Root CA", kind="externe", sub="clé offline, dans un HSM\nsert quelques fois par an")
d.frame("plateforme", 300, 80, 740, 215, "Plateforme PKI", kind="systeme")
d.text("plateforme-ex", 314, 108, 600, 20, "Vault PKI, Infisical, AWS Private CA…", size=12, color="#475569")
d.box("emettrice", 320, 140, 165, 70, "Issuing CA", kind="agent", size=14, sub="signe les certificats\ndes services")
d.box("politiques", 500, 140, 165, 70, "Policies", kind="service", size=14, sub="qui demande quel nom,\npour quelle durée")
d.box("inventaire", 680, 140, 165, 70, "Inventory et audit", kind="service", size=14, sub="alerte avant\nexpiration")
d.box("revocation", 860, 140, 165, 70, "Revocation", kind="service", size=14, sub="CRL, OCSP")
d.edge("e0", "racine", "emettrice", exit=(1, 0.5), entry=(0, 0.5))
d.badge("b0", 290, 175, "0")

# Identité d'exécution
d.box("identite", 390, 325, 300, 64, "Workload identity", kind="externe", size=14,
      sub="Kubernetes service account, IAM role")

# Service client
d.frame("svc-c", 40, 430, 470, 250, "Service client", kind="zone")
d.box("agent-c", 60, 470, 200, 60, "Certificate agent", kind="outil", size=14, sub="cert-manager, SPIRE…")
d.box("app-c", 290, 470, 200, 60, "Application cliente", kind="agent", size=14)
d.box("ks-c", 60, 570, 200, 84, "Keystore", kind="donnees", shape="cylinder", size=14, sub="clé générée sur place\n+ certificat short-lived")
d.box("ts-c", 290, 570, 200, 84, "Truststore", kind="donnees", shape="cylinder", size=14, sub="certificat(s) de CA")

# Service serveur
d.frame("svc-s", 570, 430, 470, 250, "Service serveur", kind="zone")
d.box("app-s", 590, 470, 200, 60, "Application serveur", kind="agent", size=14)
d.box("agent-s", 820, 470, 200, 60, "Certificate agent", kind="outil", size=14, sub="cert-manager, SPIRE…")
d.box("ts-s", 590, 570, 200, 84, "Truststore", kind="donnees", shape="cylinder", size=14, sub="certificat(s) de CA")
d.box("ks-s", 820, 570, 200, 84, "Keystore", kind="donnees", shape="cylinder", size=14, sub="clé générée sur place\n+ certificat short-lived")

# Demandes et certificats
d.edge("dem-c", "agent-c", "emettrice", exit=(0.5, 0), entry=(0.25, 1), points=[(160, 255), (361.25, 255)], start_arrow="block")
d.edge("dem-s", "agent-s", "emettrice", exit=(0.5, 0), entry=(0.75, 1), points=[(920, 255), (443.75, 255)], start_arrow="block")
d.badge("b12c", 160, 300, "1-2")
d.badge("b3c", 160, 400, "3")
d.badge("b12s", 920, 300, "1-2")
d.badge("b3s", 920, 400, "3")

# L'identité d'exécution prouve « je suis ce service »
d.edge("id-c", "identite", "agent-c", exit=(0, 0.5), entry=(0.75, 0), points=[(210, 357)], dashed=True, arrow="none", color="#94a3b8")
d.edge("id-s", "identite", "agent-s", exit=(1, 0.5), entry=(0.25, 0), points=[(870, 357)], dashed=True, arrow="none", color="#94a3b8")

# Dans chaque service
d.edge("w-c", "agent-c", "ks-c", exit=(0.5, 1), entry=(0.5, 0))
d.edge("w-s", "agent-s", "ks-s", exit=(0.5, 1), entry=(0.5, 0))
d.edge("mtls", "app-c", "app-s", "mTLS", exit=(1, 0.5), entry=(0, 0.5), start_arrow="block", color="#4f46e5", width=2.4, offset=(0, -14))

d.text("legende", 40, 700, 1000, 60,
       "0 · La root CA signe l'issuing CA, puis repasse offline.   1-2 · L'agent prouve sa workload identity et envoie un CSR (clé publique seule).\n"
       "3 · La plateforme renvoie un certificat short-lived ; l'agent le renouvelle bien avant l'expiration.",
       size=13, color="#475569")
