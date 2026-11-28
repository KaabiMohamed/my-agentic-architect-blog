---
slug: agents-pilote-production
title: "Agents IA : de la démo qui impressionne à la production qui tient"
description: "Thoughtworks et Parloa sur ce qui fait passer un agent du pilote à la production : observabilité, évaluation, garde-fous et control plane centralisé."
authors: [mohamed]
tags: [compte-rendu, agents, observabilite, evaluation]
---

Un agent qui brille en démo, tout le monde en a vu. Un agent qui tient à l'échelle d'une entreprise, avec ses coûts, ses audits et ses centaines de cas limites, c'est une autre histoire. C'est exactement la question de cet épisode de *Pragmatism in Practice*, le podcast de Thoughtworks.

Je l'ai écouté avec une idée en tête : qu'est-ce que je dois prévoir dans l'architecture pour que le pilote ne reste pas un pilote ?

<!-- truncate -->

:::info L'épisode
**Podcast** Pragmatism in Practice (Thoughtworks), diffusé à l'origine sur Tech Transformed (EM360) · **Épisode** « How to take AI agents from pilot to production at scale » · **Diffusé le** 5 novembre 2026 · **Durée** 25:59 · [Écouter l'épisode](https://www.thoughtworks.com/insights/podcasts/pragmatism-in-practice/how-to-take-ai-agents-from-pilot-to-production-at-scale)
**Intervenants** : Christina Stathopoulos (animatrice, host de Tech Transformed chez EM360, fondatrice de Dare to Data), Italo Vietro (VP of Engineering chez Parloa, IA conversationnelle pour centres de contact), Joshua « Josh » Burks (responsable Global Managed Services, Thoughtworks)
**À noter** : la transcription complète est disponible sur la page de l'épisode. Ressource liée : *Thoughtworks Global CIO Survey 2026, Who Governs Enterprise AI?*
:::

## L'architecte devient « orienté produit »

Premier constat : le travail d'ingénierie glisse. On passe de l'exécution de tâches à l'**orchestration architecturale**.

Italo parle de **« product-minded architects »**. Ce sont des architectes qui partent du problème et des résultats attendus, pas de la techno. Ça paraît évident, mais avec les agents, la tentation de commencer par l'outil est énorme.

Josh élargit la focale côté prestataires. Il décrit un glissement en trois temps : du *labor arbitrage* au *technology arbitrage*, puis au **« value arbitrage »**. Autrement dit, un prestataire n'est plus jugé sur le nombre de personnes, de tickets ou sur ses SLA, mais sur les résultats métier.

## Trois étapes avant de déployer

Italo propose un chemin assez simple vers la production.

**1. Coût et valeur.** On définit le problème et la valeur attendue avant de chercher à réduire les effectifs. Pas l'inverse.

**2. Observabilité.** Il faut savoir quels agents tournent et ce qu'ils font. Sa question test m'a marqué : savez-vous combien d'agents tournent aujourd'hui dans votre organisation ? Si la réponse est floue, on n'est pas prêt.

**3. Évaluation.** Chaque agent passe par des évaluations et des simulations pour gagner en confiance avant le déploiement. C'est un sujet que j'ai creusé dans mon billet sur la [simulation déterministe](./2026-11-21-simulation-deterministe-agentique.md).

## Encadrer le non-déterminisme

Les garde-fous évoqués tiennent en trois idées.

- **L'hybride.** Le comportement non déterministe des agents est encadré par des **contrôles déterministes**.
- **La sandbox.** Les agents tournent dans des environnements contrôlés. On détecte les dérives et on garde la possibilité de **couper un agent**.
- **Le model mix.** Chaque tâche est routée vers le bon modèle. Un mauvais choix, c'est à la fois de mauvais résultats et une facture salée.

## Le control plane centralisé selon Josh

C'est pour moi le cœur de l'épisode. Josh décrit un control plane qui repose sur trois piliers.

| Pilier | Contenu |
| --- | --- |
| Observabilité unifiée | Logs, métriques et traces de tous les agents |
| Skills gouvernés | Des skills versionnés, gouvernés et réutilisables, plutôt que des prompts isolés |
| Sécurité et gouvernance | Budgets de tokens, contrôle d'accès, évaluation LLM-as-judge, auditabilité complète pour le RSSI et la conformité |

Le passage des prompts isolés aux skills gouvernés me parle beaucoup. C'est la différence entre du bricolage qui marche et un actif qu'on peut maintenir.

## Ne pas rejouer le film du cloud

Les intervenants rappellent le piège du **lift-and-shift** vécu avec le cloud. Il faut moderniser d'abord les opérations et les fondations.

La raison est simple : l'IA amplifie ce sur quoi elle est construite. En bien comme en mal.

## Les risques, et à quoi ressemble le succès

Les plus gros risques cités : résoudre le mauvais problème, laisser proliférer des agents non gouvernés, et ouvrir des failles de sécurité. Ce dernier point pèse particulièrement sur les domaines sensibles, comme les transactions bancaires.

Pour Italo, le succès se voit dans des conversations d'agents transparentes, fiables et moins chères, qui font monter le CSAT. Il ajoute l'adaptation de la voix aux langues et dialectes locaux.

Pour Josh, le signe qui ne trompe pas, c'est quand le changement interne suit le rythme du changement externe. Et quand les clients passent de SLA au ticket à des résultats métier mesurés.

## Ce que j'en retiens pour l'architecture

1. **Me positionner en « product-minded architect ».** Je pars du problème du voyageur et de la valeur, la techno vient après.
2. **Proposer un control plane** pour un [assistant de voyage IA](/parcours/cas-usage-voyage) : observabilité unifiée, skills gouvernés et versionnés, sécurité (budgets de tokens, accès, LLM-as-judge, audit).
3. **Évaluer avant de déployer.** Des évaluations et des simulations systématiques sur chaque agent, avec un kill switch.
4. **Jouer le model mix** pour tenir à la fois les coûts et la qualité.
5. **Mon argument d'intégrateur :** pas de lift-and-shift. On modernise d'abord les fondations d'intégration, parce que l'IA amplifie l'existant.
