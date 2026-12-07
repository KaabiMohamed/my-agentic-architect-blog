---
title: "Cas d'usage : assistant de pré-consultation"
sidebar_label: Vue d'ensemble
sidebar_position: 1
description: "Le troisième cas de référence : un assistant qui recueille, en plusieurs étapes, ce que le médecin veut savoir avant un rendez-vous, puis produit une synthèse relue par le médecin."
---

# Cas d'usage : assistant de pré-consultation

Le troisième cas de référence de la documentation : un **assistant de pré-consultation** pour un cabinet de médecine générale. Avant le rendez-vous, le patient échange avec l'assistant sur le site ou l'app du cabinet. L'assistant recueille, étape par étape, ce que le médecin veut savoir, puis produit une **synthèse** que le médecin relit avant la consultation.

:::caution Produit fictif
Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical. Les red flags, les messages et les exemples de cette section sont fictifs et non exhaustifs.
:::

:::tip En bref
- **Le code possède le parcours** : il connaît les étapes, valide les slots et décide quand on passe à l'étape suivante. Le modèle ne fait que proposer.
- Chaque information retenue porte sa **preuve** : la citation exacte des mots du patient, vérifiée par le code.
- **À chaque tour**, un input guard cherche des red flags. En cas de doute ou de panne, on échoue **fermé** : pas de progression, orientation vers un humain.
- L'assistant ne pose **aucun diagnostic**, ne conseille aucun traitement, ne donne aucune posologie. Un output guard le vérifie à chaque réponse.
:::

## Principe directeur

Le modèle comprend le patient et formule les questions ; le code tient le parcours, valide ce qui est retenu et décide de l'escalade. Le médecin relit tout, après coup (human-in-the-loop).

## Le domaine en bref

| Notion | Ce qu'il faut savoir |
| --- | --- |
| Pré-consultation | Un échange en plusieurs étapes, lié à un rendez-vous. Elle se reprend dans les 7 jours, puis expire. |
| Étape | Motif, Symptômes, Traitements et allergies, Antécédents, Récapitulatif. L'ordre est fixé par le code. |
| Slot | Une information attendue par une étape : `motif`, `depuis_quand`, `localisation`, `intensite`, `evolution`… |
| Preuve | La citation exacte des mots du patient qui justifie un slot. Sans preuve valide, le slot est rejeté. |
| Red flag | Un signe qui impose d'orienter le patient vers les urgences : douleur thoracique, difficulté à respirer, etc. |
| Escalade | Le code interrompt le parcours, affiche un message fixe (« Appelez le 15, ou le 112 ») et notifie le cabinet. |
| Synthèse | Le document produit pour le médecin à la fin du parcours. Il la relit avant la consultation. |
| Agenda, identité patient | Systèmes existants du cabinet, hors périmètre : l'assistant s'y relie, il ne les remplace pas. |

## Ce qui change par rapport au voyage et à l'e-commerce

| | Voyage | E-commerce | Pré-consultation |
|---|---|---|---|
| Forme de l'échange | Recherche, puis réservation | Recherche, panier, commande | Conversation en étapes, guidée par le code |
| Ce que produit l'agent | Une réservation | Une commande | Une synthèse relue par un médecin |
| Action irréversible | Ticketing | Commande, paiement | Aucune : l'assistant n'agit pas, il recueille |
| Données | Identité, paiement | Adresse, paiement | **Données de santé** (RGPD article 9) |
| Pire scénario | Réservation erronée, perte d'argent | Commande non voulue | **Risque vital** : un red flag manqué |
| Contenu non fiable | Faible | Fort (avis, fiches vendeurs) | Le message du patient lui-même |
| Human-in-the-loop | Approval avant l'émission | Approval avant la commande | Escalade immédiate, relecture du médecin après coup |

## Le scénario de référence

1. Le patient ouvre sa pré-consultation depuis le lien de son rendez-vous (`pre_consultation.started`).
2. **Motif** : « J'ai mal au genou droit depuis une dizaine de jours. » Le code retient `motif` et `depuis_quand`, chacun avec sa citation.
3. **Symptômes** : localisation, intensité de 0 à 10, évolution. Le patient écrit « je dirais cinq sur dix » ; le code retrouve la citation et accepte `intensite = 5`.
4. **Traitements et allergies**, puis **Antécédents** : des listes, éventuellement vides si le patient l'affirme (« aucune allergie connue »).
5. **Récapitulatif** : le patient valide ; la pré-consultation est terminée et immuable (`pre_consultation.completed`).
6. Une réaction, via l'outbox, rédige la synthèse ; le médecin la relit (`summary.reviewed`).
7. À n'importe quel tour, un red flag interrompt le parcours : message fixe, notification du cabinet, aucune progression tant qu'un humain n'a pas levé l'alerte.

**Déploiement progressif** : parcours sans synthèse d'abord (relecture brute des slots), puis synthèse, puis reprise sur plusieurs jours, puis ouverture à d'autres motifs de consultation.

## Pages de cette section

- [Exigences non fonctionnelles](exigences.md) : latence par tour, coût, rétention, données de santé.
- [Découverte du besoin](decouverte.md) : event storming et example mapping de l'étape Symptômes.
- [Architecture](architecture.md) : C4, graphe du tour, ports et adaptateurs, ADR.
- [Sécurité, red flags et escalade](securite.md) : guards, prompt injection, minimisation des données.

## Voir aussi

- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Slots avec preuves](../fondamentaux/slots-avec-preuves.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Cas d'usage : voyage](../cas-usage-voyage/index.md) et [e-commerce](../cas-usage-ecommerce/index.md)
