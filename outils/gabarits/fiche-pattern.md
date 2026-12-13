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

## Convention du schéma

- Script `outils/schemas/fiche_<nom>.py`, rendu `static/img/schemas/fiche-<nom>.drawio.svg`, titre « <Pattern> en un coup d'œil ».
- Les participants sont des boîtes, les flèches sont numérotées et suivent les étapes de « Comment ça marche ».
- Le chemin naïf, ou le point de panne que le pattern neutralise, est en rouge pointillé, avec une boîte `risque`.
- La zone qui porte la garantie (transaction, frontière) est encadrée (`frame`, kind `systeme`).
- Le prix à payer (doublon, latence, compensation) est dans une boîte `note`.
- Une phrase en italique, en bas du schéma, résume la garantie.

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
