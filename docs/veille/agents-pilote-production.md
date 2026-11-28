---
title: "Agents : du pilote à la production (Thoughtworks)"
sidebar_label: Agents, du pilote à la production
sidebar_position: 1
description: "Thoughtworks et Parloa sur le passage d'un agent du pilote à la production : observabilité, évaluation, guardrails et control plane centralisé."
---

# Agents : du pilote à la production (Thoughtworks)

Épisode de podcast sur ce qui fait passer un agent IA d'un pilote convaincant en démo à une production qui tient à l'échelle d'une entreprise (coûts, audits, cas limites).

:::info Source
- **Podcast** : Pragmatism in Practice (Thoughtworks), diffusé à l'origine sur Tech Transformed (EM360).
- **Épisode** : « How to take AI agents from pilot to production at scale ».
- **Diffusé le** : 5 novembre 2026.
- **Durée** : 25:59.
- **Lien** : [page de l'épisode](https://www.thoughtworks.com/insights/podcasts/pragmatism-in-practice/how-to-take-ai-agents-from-pilot-to-production-at-scale) (transcription complète disponible).
- **Intervenants** :
  - Christina Stathopoulos : animatrice, host de Tech Transformed chez EM360, fondatrice de Dare to Data.
  - Italo Vietro : VP of Engineering chez Parloa (IA conversationnelle pour centres de contact).
  - Joshua « Josh » Burks : responsable Global Managed Services, Thoughtworks.
- **Ressource liée** : *Thoughtworks Global CIO Survey 2026, Who Governs Enterprise AI?*
:::

:::tip En bref
- Le rôle de l'architecte glisse de l'exécution de tâches vers l'orchestration architecturale, en partant du problème et de la valeur.
- Trois étapes avant de déployer : coût et valeur, observabilité, évaluation.
- Le non-déterminisme des agents s'encadre par des contrôles déterministes, une sandbox avec kill switch et un model mix.
- Un control plane centralisé repose sur trois piliers : observabilité unifiée, skills gouvernés, sécurité et gouvernance.
- Pas de lift-and-shift : l'IA amplifie les fondations sur lesquelles elle est construite.
:::

## Points clés

### Évolution des rôles

- **Italo Vietro** : le travail d'ingénierie passe de l'exécution de tâches à l'**orchestration architecturale**. Il décrit des *product-minded architects* : des architectes qui partent du problème et des résultats attendus, pas de la technologie. Avec les agents, la tentation de commencer par l'outil est forte.
- **Josh Burks** : côté prestataires, glissement en trois temps, du *labor arbitrage* au *technology arbitrage*, puis au *value arbitrage*. Un prestataire n'est plus jugé sur le nombre de personnes, de tickets ou sur ses SLA, mais sur les résultats métier.

### Trois étapes avant de déployer (Italo Vietro)

| Étape | Contenu |
| --- | --- |
| 1. Coût et valeur | Définir le problème et la valeur attendue avant de chercher à réduire les effectifs, pas l'inverse. |
| 2. Observabilité | Savoir quels agents tournent et ce qu'ils font. Question test : l'organisation sait-elle combien d'agents tournent aujourd'hui ? Une réponse floue signale qu'elle n'est pas prête. |
| 3. Évaluation | Chaque agent passe par des évaluations et des simulations pour gagner en confiance avant le déploiement. |

### Guardrails pour encadrer le non-déterminisme

- **Hybride** : le comportement non déterministe des agents est encadré par des **contrôles déterministes**.
- **Sandbox** : les agents tournent dans des environnements contrôlés ; les dérives sont détectées et un **kill switch** permet de couper un agent.
- **Model mix** : chaque tâche est routée vers le modèle adapté. Un mauvais choix produit à la fois de mauvais résultats et un coût élevé.

### Control plane centralisé (Josh Burks)

| Pilier | Contenu |
| --- | --- |
| Observabilité unifiée | Logs, métriques et traces de tous les agents |
| Skills gouvernés | Des skills versionnés, gouvernés et réutilisables, plutôt que des prompts isolés |
| Sécurité et gouvernance | Token budgets, contrôle d'accès, évaluation LLM-as-judge, auditabilité complète pour le RSSI et la conformité |

Le passage des prompts isolés aux skills gouvernés fait d'un assemblage ponctuel un actif maintenable.

### Ne pas rejouer le cloud (les intervenants)

- Le piège du **lift-and-shift** vécu avec le cloud est à éviter : moderniser d'abord les opérations et les fondations.
- Raison : l'IA amplifie ce sur quoi elle est construite, en bien comme en mal.

### Risques

Risques principaux cités :

- résoudre le mauvais problème ;
- laisser proliférer des agents non gouvernés ;
- ouvrir des failles de sécurité, point particulièrement sensible dans des domaines comme les transactions bancaires.

### Critères de succès

- **Italo Vietro** : des conversations d'agents transparentes, fiables et moins chères, qui font monter le CSAT ; adaptation de la voix aux langues et dialectes locaux.
- **Josh Burks** : le changement interne suit le rythme du changement externe ; les clients passent de SLA au ticket à des résultats métier mesurés.

## Implications pour l'architecture

1. **Posture de product-minded architect** : partir du problème du voyageur et de la valeur ; la technologie vient après.
2. **Control plane** pour l'assistant de voyage IA : observabilité unifiée, skills gouvernés et versionnés, sécurité (token budgets, accès, LLM-as-judge, audit).
3. **Évaluer avant de déployer** : évaluations et simulations systématiques sur chaque agent, avec un kill switch.
4. **Model mix** pour tenir à la fois les coûts et la qualité.
5. **Argument côté intégration** : pas de lift-and-shift. Moderniser d'abord les fondations d'intégration, car l'IA amplifie l'existant.

## Voir aussi

- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md) : évaluation et simulation des agents avant déploiement.
- [Cas d'usage : assistant de voyage](../cas-usage-voyage/index.md) : application du control plane.
