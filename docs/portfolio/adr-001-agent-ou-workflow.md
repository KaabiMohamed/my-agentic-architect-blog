---
title: "ADR-001 : agent, workflow ou hybride pour la réservation"
sidebar_label: "ADR-001 : agent ou workflow"
sidebar_position: 2
description: "Décision : la réservation de voyage est hybride. Un agent comprend et conseille, un workflow durable conduit toutes les écritures engageantes."
---

# ADR-001 : agent, workflow ou hybride pour la réservation

Cet ADR décide qui conduit la réservation de l'assistant de voyage IA : un agent ouvert, un workflow, ou un hybride des deux.

| En-tête | |
| --- | --- |
| Statut | Accepté |
| Date | 2026-12-08 |
| Décideurs | Architecte solution |
| ADR liés | [ADR-002](./adr-002-exposition-mcp-rest-a2a.md), [ADR-003](./adr-003-approval-hors-modele.md), [ADR-004](./adr-004-orchestration-durable.md) |

:::tip En bref
- **Décision** : hybride. L'agent comprend, compare et conseille ; un workflow durable, côté plateforme, conduit chaque écriture engageante.
- La frontière passe entre lecture et écriture : search et pricing sont ouverts à l'agent, book, pay et ticketing ne le sont jamais un par un.
- L'agent déclenche une écriture par une seule capacité métier (`create_booking`), jamais en enchaînant lui-même les étapes.
- Coût accepté : deux mondes à tester (evals côté agent, tests de chemins côté workflow).
:::

## Contexte et forces en présence

Le parcours de réservation a deux natures. La première moitié est **conversationnelle** : le voyageur exprime une demande floue (« un vol pas trop tôt pour Montréal la semaine du 12 »), compare, change d'avis. La seconde est **transactionnelle** : créer un PNR, autoriser un paiement, émettre un billet.

| Force | Conséquence pour la décision |
| --- | --- |
| Les demandes sont variées et imprévisibles (dates flexibles, multi-destinations, préférences) | Un graphe qui énumère tous les chemins de dialogue explose ; l'agent est fait pour ça |
| Les écritures sont irréversibles ou coûteuses à compenser (billet émis, frais d'annulation selon les fare rules) | Le chemin d'écriture doit être fini, testable et auditable |
| Les offres sont périssables (`expiresAt`, repricing) | L'ordre repricing → accord → booking est une **règle**, pas une suggestion |
| L'assistant est souvent **externe** (assistant du marché), donc hors du contrôle de la plateforme | La plateforme ne peut pas compter sur la boucle de l'agent pour garantir l'ordre des écritures |
| Une conversation peut s'arrêter à tout moment (timeout, fermeture, panne du modèle) | Une saga à moitié faite ne doit pas dépendre de la reprise de la conversation |
| Le look-to-book et le coût des tokens sont surveillés | Le coût par parcours doit rester prévisible sur le chemin d'écriture |

La fiche [Agent ou workflow](../fondamentaux/agent-ou-workflow.md) pose la question qui tranche : **où vit le plan ?** Pour la lecture, le plan peut vivre dans le modèle. Pour l'écriture, il doit vivre dans le code.

[![Comparaison de l'emplacement du plan : dans un graphe, le plan est dans le code et le modèle ne choisit qu'aux embranchements prévus ; dans un agent ouvert, le plan est dans le modèle, guidé par des instructions, et encadré par des permissions et des hooks](/img/schemas/anatomie-plan.drawio.svg)](pathname:///img/schemas/anatomie-plan.drawio.svg)

*Où vit le plan : dans le modèle pour la conversation, dans le code pour les écritures.*

## Options considérées

### Option A : agent ouvert de bout en bout

L'agent enchaîne lui-même des outils unitaires : `hold_booking`, `authorize_payment`, `issue_ticket`, chacun idempotent. La confirmation du voyageur est demandée dans la conversation.

| Avantages | Inconvénients |
| --- | --- |
| Expérience la plus souple : l'agent s'adapte à tout | Le plan d'écriture vit dans le modèle : rien ne garantit l'ordre ni la compensation |
| Démarrage rapide : des outils et un prompt | Si la conversation s'arrête entre `hold_booking` et `authorize_payment`, un PNR orphelin reste ouvert |
| Peu de code d'orchestration côté plateforme | La confirmation est dans le prompt, donc oubliable ou manipulable par prompt injection |
| | Chaque assistant externe réimplémente la logique de saga, chacun à sa façon |

### Option B : workflow pur

La plateforme expose un parcours guidé en graphe : chaque état de la conversation est prévu, le modèle ne sert qu'à extraire des slots (origine, destination, dates) et à formuler les réponses.

| Avantages | Inconvénients |
| --- | --- |
| Comportement entièrement prévisible et testable chemin par chemin | Le graphe de dialogue doit énumérer les variantes de demande : il grossit vite et reste rigide |
| Coût par parcours faible et stable | Valeur faible pour le voyageur : c'est un formulaire conversationnel |
| Audit simple : le chemin suivi est dans le code | Ne s'applique pas aux assistants externes, qui ont leur propre boucle d'agent |

### Option C : hybride (retenue)

L'agent, interne ou externe, conduit la partie conversationnelle avec des outils en lecture (`search_offers`, `reprice_offer`). L'écriture passe par **une seule capacité métier**, `create_booking`, qui déclenche côté plateforme un workflow durable : approval, booking, paiement, ticketing, compensations.

| Avantages | Inconvénients |
| --- | --- |
| La souplesse de l'agent là où elle a de la valeur, la rigueur du code là où l'erreur coûte | Deux modes de vérification : evals pour l'agent, tests de chemins pour le workflow |
| L'ordre des écritures et les compensations ne dépendent plus de l'agent | La frontière doit être tenue dans le temps : chaque nouvel outil d'écriture est une tentation de la franchir |
| Fonctionne avec un assistant externe : la plateforme garde le contrôle des écritures | L'agent perd de la latitude (il ne peut pas « réparer » une étape de saga lui-même) |
| Le chemin d'écriture se teste et s'audite comme un service classique | Coût d'infrastructure du workflow durable (voir [ADR-004](./adr-004-orchestration-durable.md)) |

## Tableau de décision

Notes de 1 (mauvais) à 5 (bon). Pour la complexité, 5 signifie « simple à construire ». Les poids viennent des exigences : une écriture fausse coûte plus cher qu'une conversation moins fluide.

| Critère | Poids | A. Agent ouvert | B. Workflow pur | C. Hybride |
| --- | --- | --- | --- | --- |
| Sécurité des écritures | 30 % | 2 | 5 | 5 |
| Fiabilité et reprise après interruption | 20 % | 1 | 5 | 5 |
| Valeur pour le voyageur | 25 % | 5 | 2 | 4 |
| Coût par parcours (tokens, appels) | 10 % | 2 | 5 | 3 |
| Complexité et time-to-market | 15 % | 4 | 3 | 3 |
| **Score pondéré (sur 5)** | | **2,85** | **3,95** | **4,25** |

Lecture : B et C font jeu égal sur la sécurité et la fiabilité, puisque leur chemin d'écriture est le même. L'écart vient de la valeur pour le voyageur. A est rapide à démarrer mais échoue sur les deux critères les plus lourds. La complexité de B est notée 3 et non 5 : le graphe de dialogue qui couvre les demandes réelles est un chantier en soi.

## Décision

La réservation est **hybride**. L'agent comprend la demande, cherche, compare, explique et recueille l'intention du voyageur. Toute écriture engageante (booking, paiement, ticketing, change, cancel) est exécutée par un **workflow durable côté plateforme**, déclenché par une capacité métier unique et idempotente. Aucun outil exposé à un agent ne permet d'exécuter une étape de saga isolément.

## Conséquences

**Positives**

- L'ordre repricing → approval → booking → paiement → ticketing est garanti par le code, quel que soit l'assistant.
- Une conversation interrompue ne laisse pas de saga à moitié faite : le workflow continue ou compense seul.
- Les tool contracts restent petits : deux lectures, une écriture (voir [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)).
- L'audit d'une réservation se lit dans l'historique du workflow, pas dans une transcription de conversation.

**Négatives**

- Deux disciplines de test à tenir : evals et personas simulés pour l'agent, tests de chemins et simulation pour le workflow.
- Certaines demandes légitimes deviennent plus lentes : un changement de siège en cours de saga attend la fin du workflow.
- Le servicing (change, cancel) doit suivre la même règle, donc avoir ses propres workflows : plus de code côté plateforme.

**Risques**

| Risque | Mitigation |
| --- | --- |
| Glissement : un outil d'écriture unitaire est ajouté « pour aller vite » | Règle de revue : tout outil `destructiveHint: true` passe par un workflow ; contrôle dans la revue du tool registry |
| L'agent présente une offre périmée comme valide | `reprice_offer` obligatoire et `expectedPrice` vérifié côté serveur |
| L'agent promet ce que le workflow refusera (une règle tarifaire) | Erreurs actionnables avec `hint` ; evals sur les refus fréquents |

## Conditions de réexamen

- Si un type d'écriture se révèle **entièrement réversible et sans coût** (un panier, une liste de favoris), il peut sortir du workflow, comme `set_cart_item` en e-commerce.
- Si la part de parcours abandonnés à l'étape d'approval dépasse un seuil fixé avec le produit, réexaminer la granularité de l'approval avec l'[ADR-003](./adr-003-approval-hors-modele.md), pas la frontière agent/workflow.
- Si les assistants externes savent un jour exécuter un workflow durable vérifiable par la plateforme (preuve d'exécution, reprise garantie), réexaminer l'option A. Aucun mécanisme de ce type n'est standard aujourd'hui.

## Voir aussi

- [Agent ou workflow](../fondamentaux/agent-ou-workflow.md) : où vit le plan.
- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Booking saga](../cas-usage-voyage/booking-saga.md)
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)
- [ADR-004 : orchestration durable](./adr-004-orchestration-durable.md)
- [Portfolio](./index.md)

## Sources

- Anthropic, *Building effective agents* : <https://www.anthropic.com/engineering/building-effective-agents>
