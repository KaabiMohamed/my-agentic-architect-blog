"""mTLS : la connexion, puis l'appel. Diagramme dynamique C4, style séquence."""
import c4

TYPE_SCHEMA = "dynamique"

d = c4.diagramme("dynamique", "mTLS : la connexion, puis l'appel", 1400, 960, name="Séquence mTLS")

c4.container(d, "c", 40, 70, "Client", "application", "keystore + truststore", w=220, h=90)
c4.container(d, "s", 360, 70, "Serveur", "application", "TLS termination", w=220, h=90)
c4.container(d, "app", 680, 70, "Application serveur", "application", "logique métier", w=220, h=90)

c4.groupe(d, "phaseA", 20, 180, 1050, 360, "A · Handshake TLS : chacun prouve qui il est (1 à 6)")
c4.groupe(d, "phaseB", 20, 555, 1050, 260, "B · L'appel : l'identité est connue, reste le droit d'appeler (7 à 11)")

for e in ("c", "s", "app"):
    c4.ligne_de_vie(d, e, 810)

c4.message(d, "m1", "c", "s", 240, "ouvre la connexion", "TLS", n=1)
c4.message(d, "m2", "s", "c", 290, "envoie server certificate + CertificateRequest", "TLS", n=2)
c4.message(d, "m3", "c", "c", 320, "vérifie le serveur : truststore, CA connue,\nnon expiré, bon hostname", n=3)
c4.message(d, "m4", "c", "s", 400, "envoie client certificate + CertificateVerify", "TLS", n=4,
           color="#4f46e5", width=2.4)
c4.message(d, "m5", "s", "s", 425, "vérifie le client : truststore, CA connue,\nnon expiré, non révoqué, preuve correcte", n=5)
c4.message(d, "m6", "c", "s", 505, "établit la session TLS", "TLS", n=6)

c4.message(d, "m7", "c", "s", 615, "envoie la requête (chiffrée)", "TLS", n=7)
c4.message(d, "m8", "s", "app", 665, "transmet la requête + l'identité du certificat", n=8)
c4.message(d, "m9", "app", "app", 690, "vérifie que cette identité\na le droit d'appeler", n=9)
c4.message(d, "m10", "app", "s", 755, "renvoie la réponse", n=10, reponse=True)
c4.message(d, "m11", "s", "c", 795, "renvoie la réponse (chiffrée)", "TLS", n=11, reponse=True)

c4.annotation(d, "echec", 1095, 330, 285, 80, "✕ Si 3 ou 5 échoue",
              "connexion coupée, aucune donnée échangée", genre="risque")
c4.annotation(d, "refus", 1095, 660, 285, 80, "✕ 9 : sinon, refus (HTTP 403)",
              "authentifier n'est pas autoriser", genre="risque")

d.text("note", 30, 835, 1340, 30,
       "Le handshake prouve qui parle ; seule l'étape 9 décide si cet appel est permis.",
       size=14, italic=True, color="#475569")
c4.legende(d, 30, 895, largeur_case=150)
