---
title: "Ligne éditoriale : rester au niveau architecture"
authors: mohamed
tags: [site, conception]
---

Les fiches restent désormais au niveau architecture : décisions, compromis, frontières, contrats, risques. Le code applicatif, la configuration et les pas-à-pas en sont sortis.

<!-- truncate -->

Une relecture complète des 70 pages a retiré environ 2 200 lignes de code. Chaque bloc portait une idée ; elle survit sous une autre forme :
- un tableau « option / compromis / quand » ou « champ / rôle / pourquoi » ;
- un schéma, souvent un diagramme d'états ou une séquence (dix-sept nouveaux schémas) ;
- un lien vers le code du dépôt, pour le PoC et le lab OpenTelemetry.

Seuls restent des contrats courts, de dix lignes au plus, quand le texte en tire une décision : un schéma d'outil, un en-tête `traceparent`, des claims OAuth, un format d'erreur, un gabarit d'ADR. Les titres construits sur un outil ont été renommés autour du sujet : [Prompt registry](/docs/fondamentaux/prompt-registry), [State graphs](/docs/fondamentaux/state-graphs-langgraph).

La relecture a aussi ajouté des décisions qui manquaient : concurrence optimiste de l'agrégat, versionnement des prompts et des schémas, latence de l'outbox pour un red flag, évolution d'un graphe avec des conversations en cours, gouvernance des noms d'attributs dans la télémétrie.
