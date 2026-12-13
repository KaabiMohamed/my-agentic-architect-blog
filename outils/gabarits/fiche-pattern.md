# Gabarit : fiche pattern

Une fiche pattern se lit en 5 minutes. Elle sert à comprendre un pattern de bout en bout, ou à se le remettre en tête. Ce n'est pas un article de fond : le détail va dans l'article lié.

## Règles

- Entre 80 et 100 lignes de Markdown, sur deux ou trois écrans.
- **Un seul schéma draw.io**, qui se comprend seul en 30 secondes.
- Une idée par bloc : tableaux et listes courtes, pas de longs paragraphes.
- Aucun code. Les identifiants techniques (`event_id`, nom de table) sont autorisés.
- Les blocs restent dans le même ordre d'une fiche à l'autre.
- Le fichier va dans `docs/fiches-patterns/<nom>.md` et doit être ajouté au groupe « Fiches patterns » de `sidebars.js`.
- Mettre à jour la carte : statut ✅ et lien dans `docs/fiches-patterns/index.md`, nom ajouté à `ECRITES` dans `outils/schemas/fiche_carte_patterns.py`, puis régénérer le schéma.

## Convention du schéma : diagramme dynamique C4

Le schéma suit la notation du **diagramme dynamique C4** : il montre une interaction précise entre des éléments typés, dans l'ordre.

- Script `outils/schemas/fiche_<nom>.py`, rendu `static/img/schemas/fiche-<nom>.drawio.svg`, titre « <Pattern> · diagramme dynamique C4 ».
- Chaque élément porte son nom, son type entre crochets (`[Personne]`, `[Container : application]`, `[Container : base de données]`, `[Système logiciel]`) et, si utile, sa responsabilité.
- La frontière du système est encadrée (`frame`, kind `systeme`) ; ce qui est dehors est en `externe`.
- Les relations sont numérotées dans l'ordre (« 1. », « 2. »…), avec un verbe et, si utile, la technologie entre crochets (`[HTTPS]`, `[SQL]`, `[Kafka]`). Une réponse ou une lecture est en pointillé.
- Les étapes de « Comment ça marche » reprennent exactement la numérotation du schéma.
- Sous le diagramme : une boîte `risque` pour ce que le pattern interdit ou neutralise, une boîte `note` pour le prix à payer, et une phrase en italique qui résume la garantie.

## Blocs

```markdown
---
title: "Fiche : <nom du pattern>"
sidebar_label: <nom du pattern>
description: "Fiche de 5 minutes : <solution en une phrase>."
---

# <Nom du pattern>

> **En une phrase** : <le pattern en une ligne>.

| Carte d'identité | |
| --- | --- |
| **Problème** | |
| **Solution** | |
| **Garantie** | |
| **Coût** | |
| **Famille** | Intégration et données / Résilience / Cohérence / Agentique |

## Le problème
<3 à 4 lignes : une situation concrète, et ce qui casse>

## Le schéma
<schéma draw.io, puis une légende en italique>

## Comment ça marche
<3 à 5 étapes numérotées, une par flèche du schéma>

## Garantit / ne garantit pas
<tableau de deux colonnes, trois lignes>

## Quand l'utiliser, quand l'éviter
<tableau de deux colonnes, trois lignes>

## Pièges classiques
<3 ou 4 points : l'erreur, puis sa conséquence>

## Avec des agents
<2 ou 3 lignes : ce qui change quand un agent est dans la boucle>

## À retenir
<3 points>

## Patterns voisins et pour aller plus loin
<patterns liés en une ligne chacun, et le lien vers l'article de fond>
```
