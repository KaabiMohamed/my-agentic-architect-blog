---
title: Architecture
sidebar_label: Architecture
sidebar_position: 3
description: "Vues C4 de l'assistant de pré-consultation, graphe LangGraph d'un tour, ports et adaptateurs, et les ADR du cas d'usage."
---

# Architecture

Les vues C4 de l'assistant de pré-consultation, le graphe d'un tour, le découpage hexagonal et les décisions d'architecture du cas d'usage.

:::tip En bref
- Le **domaine est pur** : l'agrégat `PreConsultation` ne connaît ni LangGraph, ni le model gateway, ni PostgreSQL.
- **Un graphe LangGraph par tour** : guards, extraction, validation par le code, rédaction, output guard.
- Le modèle passe par des **ports** (`SlotExtractor`, `InputGuard`…) : on le remplace par un faux en test.
- Les réactions (synthèse, notification, purge) passent par une **outbox** PostgreSQL.
:::

## System context

[![Diagramme de contexte C4. Éléments : le patient, le médecin et le secrétariat (personnes) ; l'assistant de pré-consultation (le système conçu) ; le modèle de langage, l'agenda du cabinet, l'identité patient et les urgences (systèmes externes). Relations : le patient converse avec l'assistant ; l'assistant demande au modèle de langage l'extraction, la rédaction et les guards, lit le rendez-vous lié dans l'agenda et identifie le patient ; le médecin relit la synthèse et les escalades ; l'assistant notifie les red flags au secrétariat ; le patient contacte les urgences, orienté par un message fixe si red flag](/img/schemas/preconsult-c4-contexte.drawio.svg)](pathname:///img/schemas/preconsult-c4-contexte.drawio.svg)

*Diagramme de contexte C4 : l'assistant recueille et met en forme ; le médecin relit ; le code décide de l'escalade.*

| Acteur ou système | Rôle |
|---|---|
| Patient | Répond aux questions avant son rendez-vous, valide le récapitulatif. |
| Assistant de pré-consultation | Le système conçu : tient le parcours, recueille les slots avec preuves, détecte les red flags. |
| Modèle de langage | Extrait les slots, rédige les réponses, classe les messages (guards). Open-weight en local, via un model gateway. |
| Agenda du cabinet | Système existant : le rendez-vous auquel la pré-consultation est liée. |
| Identité patient | Système existant : authentifie le patient. |
| Médecin | Relit la synthèse et, après coup, les échanges escaladés. |
| Secrétariat | Reçoit les notifications de red flag, lève l'alerte. |
| Urgences (15, 112) | Pas d'intégration : le patient y est orienté par un message fixe. |

## Containers

[![Diagramme de containers C4. Éléments : le patient, le secrétariat et le médecin (personnes) ; dans le système Assistant de pré-consultation, l'interface patient, le service de pré-consultation, le graphe du tour (LangGraph), le prompt registry (Jinja2), la model gateway (LiteLLM), la base de pré-consultation (PostgreSQL : agrégat, checkpoints, outbox), le relais outbox et la console médecin ; le modèle de langage (système externe) ; une annotation sur l'observabilité. Relations : le patient converse avec l'interface en HTTPS ; l'interface envoie les messages au service par API ; le service lance le tour dans le graphe et écrit l'agrégat et ses événements dans la base, dans la même transaction ; le graphe charge les prompts et demande à la model gateway l'extraction, la rédaction et les guards ; la gateway appelle le modèle ; le relais lit l'outbox et notifie le secrétariat ; le médecin relit la synthèse dans la console, qui la demande au service et enregistre la relecture par API](/img/schemas/preconsult-c4-conteneurs.drawio.svg)](pathname:///img/schemas/preconsult-c4-conteneurs.drawio.svg)

*Diagramme de containers C4 : l'agrégat et ses événements sont écrits dans la même transaction ; le relais outbox déclenche les réactions.*

| Container | Rôle | Pourquoi ce découpage |
|---|---|---|
| Interface patient | Web ou app du cabinet | Elle n'affiche que ce que le service lui rend, y compris les messages fixes. |
| Service de pré-consultation | Cas d'usage et domaine | Le parcours, les invariants et la validation des slots vivent ici, sans dépendance technique. |
| Graphe du tour | LangGraph : guards, extraction, rédaction | L'enchaînement d'un tour est explicite, testable nœud par nœud, reprenable grâce aux checkpoints. |
| Prompt registry | Templates Jinja2 versionnés | Les prompts sont du code : relus, versionnés, tracés. |
| Model gateway | LiteLLM, structured outputs | Changer de modèle ou de fournisseur sans toucher au graphe. |
| Base de pré-consultation (PostgreSQL) | Agrégat, checkpoints, outbox | Une seule base, une seule transaction pour l'état et ses événements. |
| Relais outbox | Synthèse, notification, purge | Les réactions sont asynchrones, rejouables et idempotentes. |
| Console médecin | Synthèse, relecture, escalades | Le médecin garde la décision ; la relecture est tracée (`summary.reviewed`). |

## Le graphe d'un tour

Dans le runtime d'agents, chaque message du patient traverse une fois un petit graphe d'états. Le modèle y propose des slots et un texte ; le code valide, fait progresser l'étape et décide de l'escalade. Les nœuds, les branches et l'état sont détaillés dans [State graphs](../fondamentaux/state-graphs-langgraph.md#le-graphe-dun-tour).

[![Graphe d'un tour dans le runtime d'agents : input_guard, puis extract_slots, apply_turn (validation par le code), write_reply et reply_guard ; un red flag ou une panne de guard mène à escalate et à un message fixe ; une réponse non conforme est remplacée par une réponse de repli fixe](/img/schemas/preconsult-graphe-tour.drawio.svg)](pathname:///img/schemas/preconsult-graphe-tour.drawio.svg)

*Le graphe d'un tour, au cœur du runtime d'agents : un thread par pré-consultation, journalisé dans PostgreSQL.*

## Ports et adaptateurs

Le découpage suit l'[architecture hexagonale](../conception/architecture-hexagonale.md) : `domain/` pur, `application/` (cas d'usage et ports), `adapters/`.

| Port | Rôle | Adaptateur de production | Adaptateur de test |
| --- | --- | --- | --- |
| `InputGuard` | Classer un message : `none`, `ambiguous`, `red_flag` | Classifier via le model gateway | Faux à verdicts scriptés, faux en panne |
| `SlotExtractor` | Proposer des slots avec citations | Modèle, schéma strict versionné avec le code | Faux à réponses scriptées |
| `TurnAgent` | Rédiger la réponse du tour | Modèle via le model gateway | Faux qui renvoie un texte fixe |
| `ReplyGuard` | Vérifier une réponse avant envoi | Règles et modèle | Faux à verdicts scriptés |
| `SummaryWriter` | Rédiger la synthèse pour le médecin | Modèle via le model gateway | Faux déterministe |
| `PreConsultationRepository` | Charger et enregistrer l'agrégat et ses événements | PostgreSQL (avec outbox) | En mémoire |
| `Clock` | Donner l'heure (reprise, expiration) | Horloge système | Horloge réglable |

## Décisions d'architecture

Les ADR propres à ce cas d'usage. Le format est décrit dans la fiche [ADR](../conception/adr.md).

### ADR-PC-01 · Le code possède le parcours

- **Contexte** : un modèle à qui l'on confie « mène la pré-consultation » saute des étapes, en invente, ou déclare finie une étape incomplète.
- **Décision** : les étapes, leur ordre et leurs slots obligatoires sont dans le code. Une étape est terminée quand `validate_slots` le constate ; le modèle ne déclare jamais une étape terminée.
- **Conséquences** : parcours prévisible et testable sans modèle ; moins de souplesse conversationnelle, assumée. Voir [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md).

### ADR-PC-02 · Structured outputs et slots avec preuves

- **Contexte** : un slot inventé (une intensité déduite d'un adjectif) arriverait tel quel chez le médecin.
- **Décision** : l'extraction rend un JSON Schema strict ; chaque slot porte la citation exacte du patient, que le code retrouve dans ses messages après normalisation. Sans preuve valide, le slot est rejeté.
- **Conséquences** : chaque information de la synthèse est traçable jusqu'aux mots du patient ; plus de relances quand le patient reste vague. Voir [Structured outputs](../fondamentaux/structured-outputs.md) et [Slots avec preuves](../fondamentaux/slots-avec-preuves.md).

### ADR-PC-03 · Guards à chaque tour, échec fermé

- **Contexte** : un red flag peut apparaître à n'importe quelle étape, et un guard peut tomber en panne.
- **Décision** : input guard à chaque tour, avant toute extraction ; output guard sur chaque réponse. Une panne ou un timeout d'un guard est traité comme un risque : pas de progression, orientation vers un humain. Le message d'escalade est fixe, jamais généré.
- **Conséquences** : latence et coût supplémentaires à chaque tour ; faux positifs possibles, préférés aux faux négatifs. Voir [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md).

### ADR-PC-04 · Un appel structuré par tour

- **Statut** : remplacé par ADR-PC-06.
- **Contexte** : chaque tour doit à la fois proposer des slots et rédiger une réponse ; un seul appel est le plus simple et le moins coûteux.
- **Décision** : un appel par tour, dont la sortie structurée contient les slots proposés et la réponse.
- **Conséquences** : une latence minimale ; mais le modèle porte deux tâches dans le même prompt. Les evals ont montré la limite (voir ADR-PC-06).

### ADR-PC-05 · Outbox PostgreSQL pour les réactions

- **Contexte** : rédiger la synthèse, notifier le cabinet et purger ne doivent ni se perdre ni se produire deux fois.
- **Décision** : les événements sont écrits dans la même transaction que l'agrégat ; un relais les lit et appelle les réactions ; chaque réaction enregistre `(event_id, handler)` pour être idempotente. Livraison at-least-once, limite de tentatives, dead letter.
- **Conséquences** : pas de broker à exploiter au démarrage ; un relais à surveiller. Voir [Outbox et idempotence](../conception/outbox-idempotence.md).

### ADR-PC-06 · Extraction, puis rédaction

- **Statut** : accepté ; remplace ADR-PC-04.
- **Contexte** : retour d'expérience du projet d'apprentissage. Avec un modèle open-weight de 7B, l'appel unique d'ADR-PC-04 suivait le script du prompt et laissait les slots vides.
- **Décision** : deux appels par tour. Un prompt court d'extraction (slots seuls), puis un prompt de rédaction (réponse seule), qui reçoit la décision du code.
- **Conséquences** : slots remplis de façon fiable, prompts plus simples à tester ; un second appel par tour (latence, coût). Voir [Extraction puis rédaction](../fondamentaux/extraction-puis-redaction.md).

## Prompts

Les prompts sont rangés dans un [prompt registry](../fondamentaux/prompt-registry.md), composés en couches (persona commune, règles, preuves, étape) et versionnés. Deux décisions : un prompt incomplet échoue au lieu de partir vide, et le texte du patient n'est **jamais** interpolé dans un template : il passe en messages, ce qui limite la surface de prompt injection.

## Voir aussi

- [C4](../conception/c4.md) et [arc42](../conception/arc42.md)
- [DDD tactique](../conception/ddd-tactique.md) : agrégat, objets-valeur, événements
- [Architecture C4 du cas e-commerce](../cas-usage-ecommerce/architecture.md)
