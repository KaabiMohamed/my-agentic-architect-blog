"""Éléments du modèle C4 pour les schémas du site.

Toute fonction de ce module ajoute un élément typé au diagramme ET l'enregistre dans
`d.c4`, ce qui permet à `verifier_c4.py` de contrôler la notation : titre, types,
technologies, relations étiquetées, légende.

Usage minimal :

    import c4
    TYPE_SCHEMA = "dynamique"
    d = c4.diagramme("dynamique", "Listen to yourself", 1420, 760)
    c4.personne(d, "client", 30, 200, "Client")
    c4.frontiere(d, "svc", 260, 120, 660, 480, "Service de commande")
    c4.container(d, "api", 300, 190, "API commande", "application", "valide et publie")
    c4.relation(d, "r1", "client", "api", "passe une commande", "HTTPS", n=1)
    c4.legende(d, 30, 700)
"""
from __future__ import annotations

import textwrap

from schemas import Diagram

# Types de diagrammes C4 : clé de TYPE_SCHEMA -> libellé du titre.
DIAGRAMMES = {
    "contexte": "Contexte",
    "paysage": "Paysage des systèmes",
    "containers": "Containers",
    "composants": "Composants",
    "dynamique": "Dynamique",
    "deploiement": "Déploiement",
}

# Types d'éléments : clé -> (libellé entre crochets, kind de schemas.py, forme).
# La couleur dépend du type, jamais d'autre chose ; le libellé entre crochets porte le sens.
ELEMENTS = {
    "personne": ("Personne", "humain", "rounded"),
    "systeme": ("Système logiciel", "agent", "rounded"),
    "systeme_externe": ("Système logiciel externe", "externe", "rounded"),
    "container": ("Container", "service", "rounded"),
    "container_agent": ("Container", "agent", "rounded"),
    "base": ("Container", "donnees", "cylinder"),
    "container_externe": ("Container externe", "externe", "rounded"),
    "composant": ("Composant", "outil", "rounded"),
}

LEGENDE_LIBELLES = {
    "personne": "Personne",
    "systeme": "Système logiciel",
    "systeme_externe": "Système externe",
    "container": "Container",
    "container_agent": "Container agent (LLM)",
    "base": "Stockage",
    "container_externe": "Container externe",
    "composant": "Composant",
}


def diagramme(type_: str, perimetre: str, largeur: int, hauteur: int, etat: str | None = None,
              name: str | None = None) -> Diagram:
    """Crée un diagramme C4 dont le titre suit « Type · périmètre · état »."""
    if type_ not in DIAGRAMMES:
        raise ValueError(f"type C4 inconnu : {type_} (attendu : {', '.join(DIAGRAMMES)})")
    titre = " · ".join([DIAGRAMMES[type_], perimetre] + ([etat] if etat else []))
    d = Diagram(titre, largeur, hauteur, name=name or titre)
    d.c4 = {"type": type_, "elements": {}, "relations": {}, "annotations": set(),
            "legende": set(), "frontieres": set(), "groupes": set(), "vies": set()}
    return d


def _element(d, id, type_, x, y, nom, techno=None, description=None, w=220, h=None, size=15):
    libelle, kind, shape = ELEMENTS[type_]
    entete = f"[{libelle} : {techno}]" if techno else f"[{libelle}]"
    largeur = max(18, int(w / 7.4))
    lignes = textwrap.wrap(entete, largeur) or [entete]
    if description:  # un « \n » voulu dans la description est gardé
        for para in description.split("\n"):
            lignes += textwrap.wrap(para, largeur) or [""]
    if h is None:
        h = 50 + 17 * len(lignes) + (24 if shape == "cylinder" else 0)
    d.box(id, x, y, w, h, nom, kind=kind, sub="\n".join(lignes), shape=shape, size=size)
    d.c4["elements"][id] = type_
    return d.boxes[id]


def personne(d, id, x, y, nom, description=None, **kw):
    return _element(d, id, "personne", x, y, nom, None, description, **kw)


def systeme(d, id, x, y, nom, description=None, externe=False, **kw):
    return _element(d, id, "systeme_externe" if externe else "systeme", x, y, nom, None, description, **kw)


def container(d, id, x, y, nom, techno, description=None, agent=False, externe=False, **kw):
    """Une application ou un service déployable. `agent=True` pour un container piloté par un modèle."""
    type_ = "container_externe" if externe else ("container_agent" if agent else "container")
    return _element(d, id, type_, x, y, nom, techno, description, **kw)


def base(d, id, x, y, nom, techno, description=None, **kw):
    """Un stockage : base de données, topic, bucket. C'est un container au sens C4."""
    return _element(d, id, "base", x, y, nom, techno, description, **kw)


def composant(d, id, x, y, nom, techno, description=None, **kw):
    return _element(d, id, "composant", x, y, nom, techno, description, **kw)


def frontiere(d, id, x, y, w, h, nom, type_="Système logiciel"):
    """Frontière d'un système ou d'un container : tout ce qui est dedans lui appartient."""
    d.frame(id, x, y, w, h, f"{nom} [{type_}]", kind="systeme")
    d.c4["frontieres"].add(id)


def groupe(d, id, x, y, w, h, nom):
    """Regroupement visuel hors modèle (le « group » de Structurizr) : une transaction, une zone de confiance.

    Le nom dit ce qui est regroupé et, en dynamique, les relations concernées (« Une seule transaction : 1 et 2 »).
    """
    d.frame(id, x, y, w, h, nom, kind="groupe")
    d.c4["groupes"].add(id)


def noeud(d, id, x, y, w, h, nom, techno):
    """Nœud de déploiement (cluster, région, VM) pour les diagrammes de déploiement."""
    d.frame(id, x, y, w, h, f"{nom} [Nœud : {techno}]", kind="zone")
    d.c4["frontieres"].add(id)


def relation(d, id, src, dst, intention, techno=None, n=None, reponse=False, interdit=False, pos=None, **kw):
    """Une flèche unidirectionnelle, étiquetée par un verbe (et la technologie au niveau 2).

    n       : numéro d'ordre, obligatoire dans un diagramme dynamique.
    reponse : trait pointillé (réponse, lecture seule).
    interdit: le chemin que le pattern évite (rouge pointillé, non numéroté, préfixé par ✕). Un seul par schéma.
    pos     : (x, y[, largeur]) pour placer l'étiquette à la main quand elle gênerait.
    Les autres paramètres (exit, entry, points, p0, p1, at, offset) passent à Diagram.edge.
    """
    if interdit:
        n, reponse = None, True
        kw["color"] = "#dc2626"
        intention = "✕ " + intention
    label = (f"{n}. " if n is not None else "") + intention + (f" [{techno}]" if techno else "")
    if pos:
        d.edge(id, src, dst, dashed=reponse, **kw)
        d.text(f"{id}-l", pos[0], pos[1], pos[2] if len(pos) > 2 else 220, 18 * (label.count("\n") + 1) + 4,
               label, size=12, color="#dc2626" if interdit else "#0f172a")
    else:
        kw.setdefault("offset", (0, -13))
        d.edge(id, src, dst, label, dashed=reponse, size=12, **kw)
    d.c4["relations"][id] = {"label": label, "n": n, "interdit": interdit, "reponse": reponse and not interdit}


def ligne_de_vie(d, id_element, y_bas):
    """Style séquence : ligne de vie pointillée sous un élément déjà posé (container, personne…)."""
    b = d.boxes[id_element]
    vid = f"vie-{id_element}"
    d.edge(vid, None, None, p0=(b.cx, b.y + b.h), p1=(b.cx, y_bas), arrow="none", dashed=True,
           color="#94a3b8", width=1.2)
    d.c4["vies"].add(vid)
    return b.cx


def message(d, id, src, dst, y, intention, techno=None, n=None, reponse=False, interdit=False, decalage=0, **kw):
    """Style séquence : message horizontal entre les lignes de vie de src et dst, à la hauteur y.

    src == dst : boucle sur la même ligne de vie (traitement local). `decalage` déplace l'étiquette verticalement.
    """
    xs, xd = d.boxes[src].cx, d.boxes[dst].cx
    if src == dst:
        kw.setdefault("points", [(xs + 46, y), (xs + 46, y + 24)])
        relation(d, id, None, None, intention, techno, n=n, reponse=reponse, interdit=interdit,
                 p0=(xs, y), p1=(xs + 2, y + 24), pos=(xs + 54, y + 2 + decalage, 300), **kw)
        d.c4["relations"][id].update({"src": src, "dst": dst})
        return
    kw.setdefault("offset", (0, -12 + decalage))
    relation(d, id, None, None, intention, techno, n=n, reponse=reponse, interdit=interdit,
             p0=(xs, y), p1=(xd, y), **kw)
    d.c4["relations"][id].update({"src": src, "dst": dst})


LEGENDE_ANNOTATIONS = {"risque": "Risque", "note": "Remarque"}


def annotation(d, id, x, y, w, h, titre, texte=None, genre="note", legende=None):
    """Hors modèle : un risque (genre="risque") ou une remarque (genre="note").

    legende : le libellé de ce genre dans la légende. Par défaut « Risque » et « Remarque » ;
    une fiche pattern passe « Ce que le pattern évite » et « Prix à payer ».
    À placer en dehors des éléments et des frontières, pour ne pas la confondre avec un élément.
    """
    d.box(id, x, y, w, h, titre, kind=genre, sub=texte, size=14)
    d.c4["annotations"].add(id)
    if legende:
        d.c4.setdefault("legendes_annotations", {})[genre] = legende


def libelle_legende(d, genre, libelle):
    """Change le libellé d'un genre d'annotation dans la légende (équivaut à annotation(..., legende=))."""
    d.c4.setdefault("legendes_annotations", {})[genre] = libelle


def legende(d, x, y, largeur_case=170):
    """Légende générée à partir des types réellement utilisés, plus les styles de traits."""
    types = []
    for t in d.c4["elements"].values():
        if t not in types:
            types.append(t)
    cx = x
    for t in types:
        _, kind, shape = ELEMENTS[t]
        lid = f"leg-{t}"
        d.box(lid, cx, y, largeur_case, 36, LEGENDE_LIBELLES[t], kind=kind, shape="rounded", size=12)
        d.c4["legende"].add(lid)
        cx += largeur_case + 12
    genres = {d.boxes[a].kind for a in d.c4["annotations"]}
    libelles = {**LEGENDE_ANNOTATIONS, **d.c4.get("legendes_annotations", {})}
    for genre in ("risque", "note"):
        libelle = libelles[genre]
        if genre in genres:
            lid = f"leg-{genre}"
            d.box(lid, cx, y, largeur_case, 36, libelle, kind=genre, size=12)
            d.c4["legende"].add(lid)
            cx += largeur_case + 12
    rels = d.c4["relations"].values()
    traits = [("leg-rel", "relation", False, "#334155")]
    if any(r.get("reponse") for r in rels):
        traits.append(("leg-rep", "réponse, lecture", True, "#334155"))
    if any(r["interdit"] for r in d.c4["relations"].values()):
        traits.append(("leg-int", "chemin évité", True, "#dc2626"))
    for i, (lid, libelle, pointille, couleur) in enumerate(traits):
        ly = y + 6 + i * 13 if len(traits) > 2 else y + 10 + i * 18
        d.edge(lid, None, None, p0=(cx + 4, ly), p1=(cx + 54, ly), dashed=pointille, color=couleur, width=1.4)
        d.text(f"{lid}-t", cx + 62, ly - 8, 150, 16, libelle, size=11, color=couleur)
        d.c4["legende"].update({lid, f"{lid}-t"})
    if d.c4["groupes"]:
        d.frame("leg-grp", cx + 200, y, 150, 36, "groupe", kind="groupe")
        d.c4["legende"].add("leg-grp")
