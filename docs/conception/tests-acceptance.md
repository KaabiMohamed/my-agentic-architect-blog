---
title: Tests d'acceptance tracés
sidebar_label: Tests d'acceptance tracés
sidebar_position: 10
description: "Un test par exemple d'example mapping, nommé d'après lui, et un test qui vérifie que chaque exemple a son test. Application à l'assistant de pré-consultation, en pytest."
---

# Tests d'acceptance tracés

Un test d'acceptance vérifie un comportement attendu par le métier, dans ses termes. Tracé, il est relié par son nom à l'exemple qu'il prouve, et un test de traçabilité vérifie que chaque exemple a son test.

:::tip En bref
- Chaque exemple de l'example mapping devient un test, nommé `test_e<règle>_<n>_<ce_qui_est_vrai>`.
- Un test de traçabilité lit le tableau des exemples et échoue si un exemple n'a pas de test.
- Le domaine pur se teste directement ; ce qui traverse le graphe se teste avec des faux et une horloge fixe.
- Un test scripté vérifie le câblage et les règles du code ; seule une eval dit si le modèle respecte la règle.
- Un nom n'est pas une preuve : la traçabilité garantit qu'un test existe, pas qu'il vérifie bien l'exemple.
:::

## Le concept

Dans une démarche BDD ([Example mapping et BDD](./example-mapping-bdd.md)), chaque exemple devient un test d'acceptance : le test est l'exemple rendu exécutable. Gojko Adzic appelle le résultat une **documentation vivante** : une spécification qui échoue dès qu'elle n'est plus vraie.

La **traçabilité** est le lien vérifiable entre une exigence et sa preuve. Elle va dans les deux sens :

- de l'exemple au test : chaque exemple E*x*.*y* a au moins un test ;
- du test à l'exemple : le nom du test dit quel exemple il prouve.

## Le problème qu'il résout

Une spécification par exemples se dégrade de trois façons.

| Dérive | Symptôme | Conséquence |
| --- | --- | --- |
| Exemple sans test | on ajoute E3.5 au tableau, personne ne l'implémente | la règle n'est garantie par rien |
| Test sans exemple | un test vérifie un détail que personne n'a demandé | on ne sait plus quel comportement il protège |
| Tableau et tests désynchronisés | on renumérote un exemple, le test garde l'ancien nom | la couverture affichée est fausse |

Une matrice de traçabilité tenue à la main (un tableur, une colonne « testé ») ment dès le premier oubli. La solution : **faire vérifier la traçabilité par un test**.

## Application à l'assistant de pré-consultation

Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### L'organisation des tests

| Dossier | Contenu | Vitesse et dépendances |
| --- | --- | --- |
| `tests/unit/` | règle d'architecture, objets-valeur, normalisation des preuves | rapide, sans réseau |
| `tests/application/` | le monde de test : application câblée avec des faux et une horloge fixe | — |
| `tests/acceptance/` | un test par exemple, et le test de traçabilité | rapide, sans modèle ni base |
| `tests/integration/` | dépôt Postgres, outbox, checkpointer | demande un Postgres |

La règle d'architecture (le domaine n'importe ni LangGraph, ni LiteLLM, ni pilote de base) rend possibles des tests d'acceptance du domaine sans aucun faux. Voir [Architecture hexagonale](./architecture-hexagonale.md).

### Atteindre n'importe quelle étape

Chaque exemple commence au milieu du parcours. Un helper garde un tour valide par étape, dans l'ordre, et rejoue les étapes précédentes :

```python
from datetime import UTC, datetime, timedelta

from preconsultation.domain import Etape, Intensite, PreConsultation, Preuve, Slot

T0 = datetime(2026, 12, 7, 9, 0, tzinfo=UTC)

TOURS_VALIDES: dict[Etape, tuple[list[Slot], list[str]]] = {
    Etape.MOTIF: (
        [Slot("motif", "mal au genou", Preuve("mal au genou")),
         Slot("depuis_quand", "3 jours", Preuve("depuis trois jours"))],
        ["J'ai mal au genou depuis trois jours."],
    ),
    Etape.SYMPTOMES: (
        [Slot("localisation", "genou droit", Preuve("genou droit")),
         Slot("intensite", Intensite(5), Preuve("cinq sur dix")),
         Slot("evolution", "stable", Preuve("ça ne bouge pas"))],
        ["Le genou droit, cinq sur dix, ça ne bouge pas."],
    ),
    Etape.TRAITEMENTS_ALLERGIES: (
        [Slot("traitements", [], Preuve("aucun médicament")),
         Slot("allergies", [], Preuve("pas d'allergie"))],
        ["Je ne prends aucun médicament et je n'ai pas d'allergie."],
    ),
    Etape.ANTECEDENTS: (
        [Slot("antecedents", [], Preuve("jamais été opéré"))],
        ["Rien de particulier, je n'ai jamais été opéré."],
    ),
}


def atteindre(etape: Etape, now: datetime = T0) -> PreConsultation:
    """Une pré-consultation dont l'étape courante est `etape`, les précédentes faites."""
    pc = PreConsultation.demarrer("pc-1", "rdv-1", now)
    while pc.etape != etape:
        slots, messages = TOURS_VALIDES[pc.etape]
        pc.appliquer_tour(slots, messages, now)
    pc.pull_events()
    return pc


def plus_tard(jours: int) -> datetime:
    return T0 + timedelta(days=jours)
```

Le « étant donné » de chaque exemple tient en une ligne : `atteindre(Etape.SYMPTOMES)`. L'horloge est fixe ; `plus_tard(8)` la déplace, et la règle des 7 jours se teste sans attendre.

### Un fichier par règle, un test par exemple

Les tests du domaine appellent l'agrégat directement :

```python
import pytest

from preconsultation.domain import DomainError, Etape, Intensite, Preuve, Slot


def test_e3_1_sept_sur_dix_donne_une_intensite_de_7() -> None:
    pc = atteindre(Etape.SYMPTOMES)
    resultat = pc.appliquer_tour(
        [Slot("intensite", Intensite(7), Preuve("sept sur dix"))],
        ["Ça me lance, sept sur dix."],
        T0,
    )
    assert [s.nom for s in resultat.acceptes] == ["intensite"]


def test_e3_2_un_chiffre_jamais_dit_est_refuse() -> None:
    pc = atteindre(Etape.SYMPTOMES)
    resultat = pc.appliquer_tour(
        [Slot("intensite", Intensite(8), Preuve("huit"))],
        ["Ça fait vraiment mal."],
        T0,
    )
    assert resultat.acceptes == ()
    assert resultat.refus[0].motif == "citation absente des messages du patient"
    assert pc.etape is Etape.SYMPTOMES


def test_e1_3_apres_8_jours_la_reprise_est_refusee() -> None:
    pc = atteindre(Etape.SYMPTOMES)
    with pytest.raises(DomainError, match="expirée"):
        pc.appliquer_tour([], ["Me revoilà."], plus_tard(8))
```

Chaque test se lit comme la ligne du tableau. E3.2 vérifie aussi ce que l'exemple implique sans le dire : l'étape n'a pas bougé.

Les exemples qui traversent le graphe (triage, réponse de repli, réactions) passent par un **monde de test** : l'application câblée avec des faux, un dépôt en mémoire et une horloge fixe.

```python
from preconsultation.application import MESSAGE_URGENCE
from preconsultation.domain import Statut
from tests.application.monde import FakeInputGuard, Monde


@pytest.mark.asyncio
async def test_e5_1_un_red_flag_interrompt_le_parcours() -> None:
    monde = Monde(guard_rapide=FakeInputGuard(["red_flag"]))
    pc_id = await monde.demarrer_a(Etape.SYMPTOMES)

    reponse = await monde.envoyer(pc_id, "J'ai une douleur dans la poitrine qui serre.")

    assert reponse == MESSAGE_URGENCE
    pc = await monde.repo.get(pc_id)
    assert pc.statut is Statut.SUSPENDUE_RED_FLAG
    assert [e.type for e in monde.outbox] == ["red_flag.detected"]
    assert monde.extractor.appels == 0
```

La dernière assertion compte : en cas de red flag, l'extracteur n'est **jamais** appelé. Le test vérifie le routage du graphe, pas seulement l'état final.

Il ne vérifie pas que le vrai guard reconnaît cette phrase : c'est le faux qui répond `red_flag`. Cette moitié-là relève des [evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md). Produit fictif : les red flags des exemples ne constituent pas une liste médicale.

| Fichiers | Ce qu'ils appellent | Pour quels exemples |
| --- | --- | --- |
| `test_r1_reprise.py` à `test_r4_listes_vides.py`, `test_r7_recapitulatif.py` | l'agrégat et les fonctions du domaine | règles du code : preuves, complétion, reprise, confirmation |
| `test_app_triage.py` | le monde de test, avec guards factices | R5 |
| `test_app_reponses.py` | le monde de test, avec output guard factice | R6 : réponse de repli |
| `test_app_prompts.py` | le prompt rendu, sans appel au modèle | consignes portées par le prompt |

Les tests de `test_app_prompts.py` vérifient qu'une consigne est **présente** dans le prompt (« si le patient ne connaît plus le nom du médicament, accepter sa description »), pas que le modèle la respecte. Leur docstring le dit.

### La traçabilité vérifiée par un test

```python
import re
from pathlib import Path

TABLEAU = Path(__file__).parents[2] / "docs" / "example-mapping-pre-consultation.md"
TESTS = Path(__file__).parent

# Exemples pas encore testés, chacun avec une raison. La liste ne fait que diminuer.
PENDING: dict[str, str] = {}


def test_chaque_exemple_a_un_test_ou_une_raison() -> None:
    exemples = set(re.findall(r"^\| (E\d+\.\d+) \|", TABLEAU.read_text(), re.MULTILINE))
    assert len(exemples) == 21
    testes = {
        f"E{a}.{b}"
        for path in TESTS.rglob("test_*.py")
        for a, b in re.findall(r"def test_e(\d+)_(\d+)_", path.read_text())
    }
    non_testes = exemples - testes - set(PENDING)
    assert not non_testes, f"exemples sans test : {sorted(non_testes)}"
    assert not (testes & set(PENDING)), "un exemple testé est encore en attente"
    orphelins = testes - exemples
    assert not orphelins, f"tests sans exemple : {sorted(orphelins)}"
```

Ce qu'il fait :

1. **Lire le tableau.** Le test lit le Markdown que l'on édite ; la spécification n'est pas recopiée.
2. **Extraire les exemples.** `^\| (E\d+\.\d+) \|` capture la première cellule des lignes de tableau, et seulement elles : une mention « voir E3.2 » dans le texte ne compte pas.
3. **Vérifier le compte.** `len(exemples) == 21` attrape un exemple supprimé, ou une ligne mal formée que l'expression ne reconnaît plus.
4. **Lister les tests.** `def test_e(\d+)_(\d+)_` reconnaît aussi `async def`, qui contient la même chaîne.
5. **Comparer dans les deux sens.** Un exemple sans test, un exemple testé encore en attente, ou un test `test_e9_1_…` qui ne correspond à aucun exemple font échouer la suite.

`PENDING` est un dictionnaire, pas un ensemble : chaque exemple en attente porte une raison. La règle est dans le commentaire : la liste ne fait que diminuer.

Les tests sans préfixe `e` existent aussi. Ils protègent une décision (`test_q2_une_description_de_medicament_est_acceptee`) ou un cas que l'atelier n'avait pas listé. Ils ne comptent pas dans la traçabilité, mais leur nom dit leur origine.

## Compromis et alternatives

| Choix | Ce qu'il apporte | Ce qu'il coûte |
| --- | --- | --- |
| Convention de nommage et expressions régulières | zéro dépendance ; le Markdown reste la source | le lien est syntaxique : il prouve qu'un test existe, pas qu'il vérifie l'exemple |
| Compte en dur | détecte une ligne perdue ou mal formée | chaque nouvel exemple demande de toucher ce test |
| Lecture du tableau depuis les tests | une seule source de vérité | les tests dépendent de l'emplacement de la documentation |
| Tests d'acceptance surtout sur le domaine | rapides, déterministes, sans faux | les exemples du graphe passent par des faux qui peuvent diverger des vrais adaptateurs |

Alternatives :

- **Gherkin et pytest-bdd** : la traçabilité est native (le scénario *est* le test), au prix du *glue code* qui relie chaque phrase à du Python et d'un second format.
- **Marqueurs pytest** (`@pytest.mark.example("E3.1")`) : plus robustes qu'un nom, mais il faut un `conftest.py` pour les collecter.
- **Matrice dans un tableur** : fausse dès le premier oubli.
- **Couverture de code** : elle dit quelles lignes sont exécutées, pas quels comportements sont garantis.

## Pièges

- **Un nom n'est pas une preuve.** Un `test_e3_1_…` qui teste seulement `normaliser("sept sur dix")` porte le bon nom, mais ne prouve pas qu'un slot d'intensité est accepté. La revue de code lit le corps.
- **La décision dans le test, pas dans le code.** Un test qui envoie deux refus avant d'accepter une liste vide laisse croire que « deux refus » est une règle du domaine, alors qu'elle est portée par le prompt.
- **Un helper trop puissant.** `atteindre` rejoue toujours le même chemin heureux. Un bug qui n'apparaît qu'avec d'autres réponses aux étapes précédentes échappe à tous les tests. Les evals et le [deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md) couvrent d'autres chemins.
- **Un helper fragile.** Un changement de la règle de preuve casse `TOURS_VALIDES`, donc presque tous les tests à la fois. Signal utile, mais bruyant.
- **Sortir le test de traçabilité de la suite par défaut.** Il perd son rôle.
- **Faire grossir `PENDING`.** C'est une soupape, pas une liste de souhaits. Chaque entrée devrait avoir une échéance.

## Pour aller plus loin

- Gojko Adzic, *Specification by Example* (Manning, 2011) : documentation vivante et traçabilité par les exemples.
- Dan North, « Introducing BDD » (2006) : nommer les tests par le comportement.
- Matt Wynne, Aslak Hellesøy, *The Cucumber Book* (Pragmatic Bookshelf) : la version Gherkin de la même idée.
- Harry Percival, Bob Gregory, *Architecture Patterns with Python* (O'Reilly, 2020) : tests à haut et bas régime.

## Voir aussi

- [Example mapping et BDD](./example-mapping-bdd.md)
- [Architecture hexagonale](./architecture-hexagonale.md)
- [Outbox et idempotence](./outbox-idempotence.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)
