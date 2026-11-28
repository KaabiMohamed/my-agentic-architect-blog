---
title: "Compte rendu — Thoughtworks : passer les agents IA du pilote à la production"
sidebar_label: Thoughtworks — pilote → production
date: 2026-11-25
podcast: Pragmatism in Practice (Thoughtworks), diffusé à l'origine sur Tech Transformed (EM360)
episode: "How to take AI agents from pilot to production at scale"
diffusion: 2026-11-05
duree: "25:59"
url: https://www.thoughtworks.com/insights/podcasts/pragmatism-in-practice/how-to-take-ai-agents-from-pilot-to-production-at-scale
intervenants:
  - nom: Christina Stathopoulos
    role: Animatrice — host de Tech Transformed (EM360), fondatrice de Dare to Data
  - nom: Italo Vietro
    role: VP of Engineering, Parloa (IA conversationnelle pour centres de contact)
  - nom: Joshua « Josh » Burks
    role: Responsable Global Managed Services, Thoughtworks
transcription: Transcription complète disponible sur la page de l'épisode
ressource_liee: Thoughtworks Global CIO Survey 2026 — Who Governs Enterprise AI?
tags: [agentique, production, gouvernance, observabilite, evaluation, model-mix, control-plane]
---

# Thoughtworks : passer les agents IA du pilote à la production

*Compte rendu rédigé le 25 novembre 2026 dans le cadre du parcours. Résumé en mes propres mots, sans reproduction mot pour mot.*

**Question de l'épisode :** un agent qui marche en démo peut-il tenir à l'échelle d'une entreprise ?

## Le rôle change : l'architecte orientée produit

- Le travail d'ingénierie passe de l'exécution de tâches à l'**orchestration architecturale**.
- Italo parle de **« product-minded architects »** : des architectes qui partent du problème et des résultats attendus, pas de la techno.
- Josh décrit un glissement du *labor arbitrage* au *technology arbitrage*, puis au **« value arbitrage »** : les prestataires sont jugés sur les résultats métier, plus sur le nombre de personnes, de tickets ou les SLA.

## Les étapes vers la production (Italo)

1. **Coût et valeur :** définir le problème et la valeur avant de chercher à réduire les effectifs.
2. **Observabilité :** savoir quels agents tournent et ce qu'ils font. Sa question test : sait-on combien d'agents tournent aujourd'hui dans l'organisation ?
3. **Évaluation :** faire des évaluations et des simulations sur chaque agent pour gagner en confiance avant le déploiement.

## Garde-fous et choix des modèles

- **Hybride :** encadrer le comportement non déterministe des agents par des **contrôles déterministes**.
- **Sandbox :** faire tourner les agents dans des environnements contrôlés, détecter les dérives et pouvoir **couper un agent**.
- **Model mix :** router chaque tâche vers le bon modèle. Un mauvais choix donne de mauvais résultats et coûte cher.

## Le control plane centralisé (Josh)

| Pilier | Contenu |
| --- | --- |
| Observabilité unifiée | Logs, métriques et traces de tous les agents |
| Skills gouvernés | Skills versionnés, gouvernés et réutilisables, au lieu de prompts isolés |
| Sécurité et gouvernance | Budgets de tokens, contrôle d'accès, évaluation LLM-as-judge, auditabilité complète pour le RSSI et la conformité |

## La leçon du cloud

Ne pas refaire le piège du **lift-and-shift** : moderniser d'abord les opérations et les fondations, parce que l'IA amplifie ce sur quoi elle est construite, en bien comme en mal.

## Risques et signes de succès

- **Plus gros risques :** résoudre le mauvais problème, la prolifération d'agents non gouvernés, les failles de sécurité (en particulier sur des domaines sensibles comme les transactions bancaires).
- **Signes de succès (Italo) :** des conversations d'agents transparentes, fiables et moins chères qui font monter le CSAT, et l'adaptation de la voix aux langues et dialectes locaux.
- **Signes de succès (Josh) :** le changement interne suit le rythme du changement externe, et les clients passent de SLA au ticket à des résultats métier mesurés.

## À retenir pour l'architecture

1. **Me positionner en « product-minded architect » :** partir du problème du voyageur et de la valeur avant la techno.
2. **Proposer un control plane** pour un [assistant de voyage IA](../cas-usage-voyage.md) : observabilité unifiée, skills gouvernés et versionnés, sécurité (budgets de tokens, accès, LLM-as-judge, audit).
3. **Évaluation avant déploiement :** évaluations et simulations systématiques sur chaque agent, avec un kill switch.
4. **Model mix** pour tenir les coûts et la qualité.
5. **Argument d'intégrateur :** pas de lift-and-shift, moderniser les fondations d'intégration d'abord, l'IA amplifie l'existant.
