from schemas import Diagram

d = Diagram("mTLS : la connexion, puis l'appel", 1080, 850, name="Séquence mTLS")

X = {"c": 180, "s": 540, "app": 900}
d.box("c", 80, 110, 200, 60, "Client", kind="agent", sub="keystore + truststore")
d.box("s", 440, 110, 200, 60, "Serveur", kind="service", sub="terminaison TLS")
d.box("app", 800, 110, 200, 60, "Application serveur", kind="service", sub="logique métier")

d.frame("phaseA", 40, 195, 1000, 335, "A · Poignée de main : chacun prouve qui il est", kind="zone")
d.frame("phaseB", 40, 545, 1000, 265, "B · L'appel : l'identité est connue, reste le droit d'appeler", kind="zone")

for k, cx in X.items():
    d.edge(f"vie-{k}", None, None, p0=(cx, 170), p1=(cx, 805), arrow="none", dashed=True, color="#94a3b8", width=1.2)


def msg(id, s, t, y, label, **kw):
    d.edge(id, None, None, label, p0=(X[s], y), p1=(X[t], y), offset=(0, -13), **kw)


msg("m1", "c", "s", 250, "1 · ouvre la connexion")
msg("m2", "s", "c", 290, "2 · certificat serveur + « présente ton certificat »")
d.box("n3", 60, 310, 240, 66, "3 · vérifie le serveur", kind="note", size=14,
      sub="truststore : AC connue,\nnon expiré, bon nom")
msg("m4", "c", "s", 405, "4 · certificat client + preuve signée", color="#4f46e5", width=2.4)
d.box("n5", 410, 420, 260, 66, "5 · vérifie le client", kind="note", size=14,
      sub="truststore : AC connue, non expiré,\nnon révoqué, preuve correcte")
d.edge("m6", None, None, "6 · connexion chiffrée établie", p0=(X["c"], 510), p1=(X["s"], 510),
       start_arrow="block", offset=(0, -13))
d.text("echec", 688, 422, 200, 60, "Si 3 ou 5 échoue :\nconnexion coupée,\naucune donnée échangée.",
       size=13, italic=True, color="#dc2626")

msg("m7", "c", "s", 600, "7 · requête (chiffrée)")
msg("m8", "s", "app", 640, "8 · requête + identité du certificat")
d.box("n9", 760, 660, 270, 66, "9 · a-t-elle le droit ?", kind="risque", size=14,
      sub="sinon : refus (HTTP 403)\nauthentifier n'est pas autoriser")
msg("m10", "app", "s", 755, "10 · réponse", dashed=True)
msg("m11", "s", "c", 790, "11 · réponse (chiffrée)", dashed=True)
