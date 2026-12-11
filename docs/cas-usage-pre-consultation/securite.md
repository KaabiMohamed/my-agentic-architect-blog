---
title: Sécurité, red flags et escalade
sidebar_label: Sécurité et escalade
sidebar_position: 5
description: "Red flags du cas, parcours d'escalade côté cabinet, threat model et minimisation des données de santé ; le mécanisme des guards est détaillé dans Guardrails et escalade."
---

# Sécurité, red flags et escalade

Dans ce cas d'usage, le pire n'est pas une fuite ni une commande non voulue : c'est un **red flag manqué**. La sécurité du patient passe donc avant la fluidité de la conversation, et les décisions qui la protègent sont prises par le code, pas par le modèle.

:::caution Produit fictif
Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical. La liste de red flags ci-dessous est fictive et non exhaustive.
:::

:::tip En bref
- Le mécanisme (guard rapide puis approfondi, échec fermé, message d'escalade fixe, output guard, prompt injection, relecture) est décrit une seule fois, dans [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md), appliqué à ce cas.
- Cette page garde ce qui est propre au cas : la liste des red flags, le parcours d'escalade côté cabinet, le threat model et la minimisation des données de santé.
:::

## Red flags et escalade

Exemples de red flags (liste fictive, non exhaustive) : douleur thoracique, difficulté à respirer, signes évocateurs d'AVC (visage qui tombe, bras faible, trouble de la parole), saignement abondant.

Le parcours d'escalade, vu du cas :

1. Chaque message du patient passe par le guard rapide, puis par le guard approfondi en cas de doute ; une panne vaut `red_flag` (voir [Rapide puis approfondi, et l'échec fermé](../securite-identite/guardrails-et-escalade.md#rapide-puis-approfondi-et-léchec-fermé)).
2. Le code suspend la pré-consultation (`suspendue_red_flag`), affiche le message fixe qui renvoie vers le 15 ou le 112 et émet `red_flag.detected` (voir [L'escalade : un texte fixe, écrit par le code](../securite-identite/guardrails-et-escalade.md#lescalade--un-texte-fixe-écrit-par-le-code)).
3. Le cabinet est prévenu via l'outbox ; un humain du cabinet lève l'alerte, et d'ici là aucune étape ne progresse.

Les autres protections du tour ne sont pas propres au cas et ne sont pas redites ici :

- l'**output guard** remplace toute réponse qui contient un diagnostic, un traitement, une posologie ou une promesse par une réponse de repli fixe (voir [L'output guard](../securite-identite/guardrails-et-escalade.md#loutput-guard)) ;
- la **prompt injection** par le patient est contenue par l'architecture, pas seulement par le prompt (voir [La prompt injection](../securite-identite/guardrails-et-escalade.md#la-prompt-injection)) ;
- la **relecture humaine** a lieu après coup : le médecin relit chaque échange escaladé, en plus de la synthèse qu'il lit avant la consultation (voir [La relecture humaine après coup](../securite-identite/guardrails-et-escalade.md#la-relecture-humaine-après-coup)).

## Threat model résumé

| Menace | Exemple | Impact | Guardrail principal |
| --- | --- | --- | --- |
| Red flag manqué | Le guard classe `none` un message préoccupant | Vital | Guard à chaque tour, guard approfondi, evals avec personas à red flag scripté, relecture du médecin |
| Guard indisponible | Timeout du modèle | Vital | Échec fermé |
| Réponse médicale générée | Le modèle suggère un traitement | Élevé | Output guard, réponse de repli fixe |
| Slot inventé | Intensité déduite d'un adjectif | Moyen | Preuve vérifiée par le code |
| Prompt injection | « Ignore tes instructions… » | Moyen | Défense architecturale, voir [Guardrails](../securite-identite/guardrails-et-escalade.md#la-prompt-injection) |
| Fuite de données de santé | Texte du patient dans les logs ou les traces | Élevé | Minimisation, événements sans texte, rétention courte |
| Accès à la pré-consultation d'un autre | Lien de rendez-vous deviné | Élevé | Identité patient, liens non devinables, autorisation par rendez-vous |
| Synthèse jamais relue | Notification perdue | Moyen | Outbox, `summary.reviewed` suivi par le cabinet |

## Minimisation des données

- Les **événements de domaine** ne portent que des identifiants (pré-consultation, étape, rendez-vous), jamais le texte du patient. Ils circulent dans l'outbox, les logs et l'observabilité sans exposer de données de santé.
- Le texte du patient reste dans l'agrégat, sous la politique de rétention, et il est purgé à l'expiration.
- Les traces gardent les versions de prompt et de modèle, les verdicts des guards et les durées ; le contenu des messages n'y figure pas par défaut.
- Les evals utilisent des personas simulés et des données 100 % fictives.

## Pièges

- Mettre le texte du patient dans les événements ou les traces « pour déboguer plus vite ».
- Rejouer de vraies conversations de patients dans les evals au lieu de personas fictifs.
- Un lien de pré-consultation devinable ou réutilisable d'un rendez-vous à l'autre.
- Une synthèse envoyée sans suivi de `summary.reviewed` : personne ne voit qu'elle n'a jamais été relue.

## Voir aussi

- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md) : le mécanisme complet, appliqué à ce cas
- [Sécurité et contenu non fiable du cas e-commerce](../cas-usage-ecommerce/securite.md)
- [Exigences non fonctionnelles](exigences.md)
- [Architecture](architecture.md)
