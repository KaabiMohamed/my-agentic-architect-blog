"""Vérifie que les schémas du site respectent le modèle C4.

    python3 outils/schemas/verifier_c4.py                 # tous les schémas
    python3 outils/schemas/verifier_c4.py fiche_outbox    # un ou plusieurs modules
    python3 outils/schemas/verifier_c4.py --strict        # code de sortie 1 au moindre écart

Chaque module de schéma déclare TYPE_SCHEMA :
- un type C4 : contexte, paysage, containers, composants, dynamique, deploiement ;
- « etats » : comportement d'un seul élément (états d'un événement, graphe d'un agent),
  admis en complément de C4 ;
- « processus » : étapes d'un traitement à l'intérieur d'un élément (pipeline RAG, couches de
  guardrails), admis en complément de C4, comme un diagramme d'activité ;
- « conceptuel » : schéma non technique (rôles, méthode, carte de notions), hors C4.
"""
from __future__ import annotations

import importlib
import sys
from pathlib import Path

ICI = Path(__file__).parent
sys.path.insert(0, str(ICI))

from schemas import Box, Edge  # noqa: E402
import c4  # noqa: E402

OUTILS = {"schemas", "generer", "c4", "verifier_c4"}
HORS_C4 = {"etats", "processus", "conceptuel"}


def verifier(nom: str) -> tuple[str, list[str]]:
    m = importlib.import_module(nom)
    type_ = getattr(m, "TYPE_SCHEMA", None)
    d = m.d
    if type_ is None:
        return "non classé", ["TYPE_SCHEMA absent : déclarer un type C4, « etats » ou « conceptuel »"]
    if type_ in HORS_C4:
        return f"hors C4 ({type_})", []
    if type_ not in c4.DIAGRAMMES:
        return "erreur", [f"TYPE_SCHEMA inconnu : {type_}"]
    meta = getattr(d, "c4", None)
    if meta is None:
        return "non conforme", ["diagramme construit sans c4.diagramme() : titre, types et relations non contrôlés"]
    ecarts = []
    if meta["type"] != type_:
        ecarts.append(f"TYPE_SCHEMA = {type_} mais diagramme créé en {meta['type']}")
    connus = set(meta["elements"]) | meta["annotations"] | meta["legende"]
    for rid, r in meta["relations"].items():
        for cote in ("src", "dst"):
            if r.get(cote) and r[cote] not in meta["elements"]:
                ecarts.append(f"message {rid} : {r[cote]} n'est pas un élément C4")
    for it in d.items:
        if isinstance(it, Box) and it.id not in connus:
            ecarts.append(f"boîte « {it.label} » sans type C4 (utiliser c4.container, c4.personne… ou c4.annotation)")
        if isinstance(it, Edge) and it.id not in meta["relations"] and it.id not in meta["legende"] \
                and it.id not in meta.get("vies", set()):
            ecarts.append(f"flèche {it.id} sans étiquette C4 (utiliser c4.relation)")
    if sum(1 for r in meta["relations"].values() if r.get("interdit")) > 1:
        ecarts.append("plus d'un chemin interdit : n'en garder qu'un, le plus parlant")
    nums = sorted(r["n"] for r in meta["relations"].values() if r["n"] is not None)
    if type_ == "dynamique" and nums != list(range(1, len(nums) + 1)):
        ecarts.append(f"numérotation non continue : {nums}")
    for rid, r in meta["relations"].items():
        if not r["label"].strip():
            ecarts.append(f"relation {rid} sans verbe")
        if type_ == "dynamique" and r["n"] is None and not r.get("interdit"):
            ecarts.append(f"relation {rid} non numérotée (obligatoire en diagramme dynamique)")
    if not meta["legende"]:
        ecarts.append("pas de légende (c4.legende)")
    if type_ in {"containers", "composants", "dynamique", "deploiement"}:
        for eid, t in meta["elements"].items():
            if t.startswith(("container", "composant", "base")) and ":" not in (d.boxes[eid].sub or "").split("\n")[0]:
                ecarts.append(f"« {d.boxes[eid].label} » sans technologie")
    return ("conforme" if not ecarts else "non conforme"), ecarts


def main(argv: list[str]) -> int:
    strict = "--strict" in argv
    noms = [a for a in argv if not a.startswith("--")] or sorted(
        f.stem for f in ICI.glob("*.py") if f.stem not in OUTILS)
    bilan: dict[str, int] = {}
    for nom in noms:
        statut, ecarts = verifier(nom)
        bilan[statut] = bilan.get(statut, 0) + 1
        print(f"{statut:<22} {nom}")
        for e in ecarts:
            print(f"    - {e}")
    print("\n" + " · ".join(f"{k} : {v}" for k, v in sorted(bilan.items())))
    a_corriger = bilan.get("non conforme", 0) + bilan.get("non classé", 0) + bilan.get("erreur", 0)
    return 1 if strict and a_corriger else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
