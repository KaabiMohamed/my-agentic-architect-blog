---
title: "ADR-003 : obtenir l'approval du voyageur hors du modèle"
sidebar_label: "ADR-003 : approval hors du modèle"
sidebar_position: 4
description: "Décision : approval out-of-band en deux appels avec la même idempotency key, liée à l'empreinte du payload, plutôt qu'un prompt ou un outil approve."
---

# ADR-003 : obtenir l'approval du voyageur hors du modèle

Cet ADR décide comment la plateforme obtient l'accord du voyageur avant une écriture engageante (réservation, paiement), de façon que le modèle ne puisse ni l'oublier ni le fabriquer.

| En-tête | |
| --- | --- |
| Statut | Accepté |
| Date | 2026-12-08 |
| Décideurs | Architecte solution |
| ADR liés | [ADR-001](./adr-001-agent-ou-workflow.md) (fonde), [ADR-002](./adr-002-exposition-mcp-rest-a2a.md) (canal d'exposition), [ADR-004](./adr-004-orchestration-durable.md) (dépend de) |

:::tip En bref
- **Décision** : approval out-of-band. Le premier appel de `create_booking` renvoie `PENDING_APPROVAL`, le voyageur approuve sur un canal de la plateforme, le second appel avec **la même idempotency key** exécute.
- L'approval est liée au couple (clé, empreinte du payload) : si le prix ou l'offre change, elle ne vaut plus.
- Ce que le voyageur approuve est rendu par la plateforme à partir du payload, jamais à partir d'un résumé du modèle.
- Coût accepté : de la friction (un second canal) et une dépendance à l'application ou à l'identity provider.
:::

## Contexte et forces en présence

L'[ADR-001](./adr-001-agent-ou-workflow.md) place toute écriture dans un workflow. Ce workflow ne doit démarrer qu'avec un accord réel du voyageur. La question est : **qui produit la preuve de cet accord ?**

| Force | Conséquence pour la décision |
| --- | --- |
| Le modèle peut être manipulé par une prompt injection (une description d'offre, un e-mail collé dans la conversation) | Tout accord qui transite par le modèle est falsifiable |
| L'assistant est souvent externe : la plateforme ne voit pas la conversation | Elle ne peut pas vérifier qu'une question a été posée ni ce qui a été répondu |
| Les annotations MCP (`destructiveHint`) sont des indications pour le client, sans garantie | Le contrôle doit être exécuté côté serveur |
| Les offres sont périssables et le prix peut changer entre l'accord et l'exécution | L'accord doit porter sur un payload précis, pas sur une intention vague |
| Un tool call peut expirer ; l'agent rappelle | L'accord et l'exécution doivent se retrouver malgré les retries |
| Chaque étape ajoutée fait perdre des voyageurs | La friction est un coût métier réel, à mesurer |

La règle du cas d'usage est explicite : un agent conversationnel ne transforme jamais une intention ambiguë en opération irréversible ([Booking saga](../cas-usage-voyage/booking-saga.md)).

## Options considérées

### Option A : confirmation dans le prompt

Le system prompt demande à l'agent de toujours confirmer avec le voyageur ; l'outil reçoit un argument `confirmed: true`.

| Avantages | Inconvénients |
| --- | --- |
| Aucune friction supplémentaire | L'argument est produit par le modèle : une prompt injection ou une erreur suffit à le mettre à `true` |
| Aucun développement côté plateforme | Aucune preuve exploitable en cas de litige |
| Fonctionne avec tout assistant | Sur un assistant externe, la plateforme ne contrôle même pas le prompt |

### Option B : un outil `approve_booking`

L'agent appelle `approve_booking(bookingId)` quand le voyageur dit oui.

| Avantages | Inconvénients |
| --- | --- |
| Une trace de l'approbation côté serveur | Le modèle peut appeler l'outil lui-même : l'accord reste fabriqué par le modèle |
| Contrat simple, portable | Donne l'illusion d'un contrôle ; c'est l'anti-pattern cité par la fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) |
| Pas de nouveau canal | La trace prouve qu'un outil a été appelé, pas qu'un humain a consenti |

### Option C : elicitation MCP

Pendant l'appel de `create_booking`, le MCP server envoie une demande d'elicitation ; le client MCP la présente au voyageur et renvoie sa réponse (accepter, refuser, annuler).

| Avantages | Inconvénients |
| --- | --- |
| Mécanisme standard du protocole, la question ne passe pas par le modèle | La réponse transite par le client : la plateforme ne peut pas prouver qu'un humain a répondu ni ce qui lui a été affiché |
| Friction faible : la question apparaît dans l'assistant | Support variable selon les clients MCP |
| | Lié à MCP : rien d'équivalent pour la surface REST de l'[ADR-002](./adr-002-exposition-mcp-rest-a2a.md) |

:::caution À vérifier
Des évolutions de la spécification MCP prévoient une elicitation qui redirige l'utilisateur vers une URL du serveur, ce qui rapprocherait l'option C de l'option D. Le support réel par les clients ciblés est à vérifier avant de s'en servir comme canal d'approval.
:::

### Option D : approval out-of-band en deux appels, même idempotency key (retenue)

1. L'agent appelle `create_booking` avec une idempotency key K générée une fois pour l'intention. La plateforme revalide le prix, enregistre (K, empreinte du payload) et crée une demande d'approval.
2. Le voyageur reçoit la demande sur un canal de la plateforme : notification push dans l'application, ou CIBA quand l'identity provider le permet. L'écran affiche l'offre, le prix et les passagers, **rendus par la plateforme** à partir du payload.
3. L'agent rappelle `create_booking` avec **la même clé K**. Si l'approval est `APPROVED` pour la même empreinte, le workflow démarre ; sinon la plateforme renvoie l'état (`PENDING_APPROVAL`, `APPROVAL_DENIED`, `APPROVAL_EXPIRED`).

[![Diagramme dynamique en style séquence entre l'Agent (container agent), le MCP server de la plateforme de voyage et le Voyageur (personne). Lecture seule, 1 à 4 : 1 l'Agent appelle search_offers(CDG, JFK, 2026-12-18), 2 le MCP server renvoie les offres avec offerId et expiresAt, 3 l'Agent appelle reprice_offer(offerId), 4 le MCP server renvoie CONFIRMED à 612 EUR. Écriture engageante, 5 à 10 : 5 l'Agent appelle create_booking(offerId, 612 EUR, K), 6 le MCP server renvoie PENDING_APPROVAL, 7 il envoie une demande d'approval au Voyageur en push ou CIBA, 8 le Voyageur approuve hors du modèle, 9 l'Agent rappelle create_booking avec la même clé K, 10 le MCP server renvoie CONFIRMED et le PNR](/img/schemas/interfaces-booking.drawio.svg)](pathname:///img/schemas/interfaces-booking.drawio.svg)

*Diagramme dynamique C4 : l'approval naît sur un canal du voyageur (7 et 8) ; la clé K relie l'intention, l'accord et l'exécution.*

| Avantages | Inconvénients |
| --- | --- |
| Le modèle ne peut ni fabriquer ni contourner l'accord | Friction : le voyageur doit avoir l'application ou un canal enrôlé |
| Preuve d'audit : qui a approuvé, quoi (empreinte), quand, sur quel canal | Latence : la réservation attend une action humaine |
| Indépendant du protocole : même mécanisme pour MCP et REST | Approval service, notifications et expiration à construire et à opérer |
| Un changement de prix invalide l'accord (empreinte différente) | Dépendance à l'identity provider pour CIBA, à défaut à l'application |

## Tableau de décision

Notes de 1 (mauvais) à 5 (bon). Pour la friction et la complexité, 5 signifie « faible ».

| Critère | Poids | A. Prompt | B. Outil `approve` | C. Elicitation MCP | D. Out-of-band |
| --- | --- | --- | --- | --- | --- |
| Sécurité : accord non falsifiable par le modèle | 35 % | 1 | 1 | 3 | 5 |
| Preuve et audit | 20 % | 1 | 2 | 2 | 5 |
| Friction pour le voyageur | 20 % | 5 | 5 | 4 | 2 |
| Portabilité entre assistants et surfaces | 15 % | 5 | 5 | 2 | 4 |
| Complexité de mise en œuvre | 10 % | 5 | 4 | 4 | 2 |
| **Score pondéré (sur 5)** | | **2,80** | **2,90** | **2,95** | **3,95** |

Lecture : A, B et C sont proches et gagnent sur la friction. Ils échouent sur le critère le plus lourd, qui est la raison d'être de l'ADR. D est le seul à produire un accord que le modèle ne peut pas fabriquer. Sa note de friction est la plus basse : c'est le coût assumé de la décision.

## Décision

Toute écriture engageante exige une **approval out-of-band**. `create_booking` fonctionne en deux appels avec la **même idempotency key** : le premier crée une demande d'approval liée à (K, empreinte du payload) et renvoie `PENDING_APPROVAL` ; le second exécute si, et seulement si, une approval `APPROVED` existe pour cette clé et cette empreinte. Le contenu présenté au voyageur est rendu par la plateforme. Il n'existe aucun outil d'approbation appelable par un modèle.

## Conséquences

**Positives**

- Une prompt injection ne peut pas déclencher une réservation : au pire, elle déclenche une demande que le voyageur refuse.
- Chaque réservation a une preuve d'accord rattachée à un payload exact, utile en cas de litige.
- Le mécanisme est identique pour MCP et REST, et pour tout assistant.
- L'idempotency key relie naturellement l'approval au workflow ([ADR-004](./adr-004-orchestration-durable.md), `workflowId` = K).

**Négatives**

- Friction : un second canal, une action de plus. Une partie des voyageurs abandonnera à cette étape.
- Un voyageur sans application ni canal enrôlé ne peut pas réserver par un assistant sans un repli (conseiller, page web authentifiée de la plateforme).
- L'approval service, ses notifications et son expiration sont un composant de plus, sur le chemin critique.

**Risques**

| Risque | Mitigation |
| --- | --- |
| Fatigue d'approbation : le voyageur approuve sans lire | Écran court et factuel (prix, dates, passagers), rendu par la plateforme ; pas d'approval pour les lectures |
| L'agent génère une nouvelle clé à chaque retry et multiplie les demandes | Description de l'outil explicite ; détection côté serveur des demandes multiples pour la même offre et le même voyageur |
| Approval expirée pendant que le voyageur hésite | Statut `APPROVAL_EXPIRED` explicite ; durée de validité à calibrer avec le produit, alignée sur l'`expiresAt` de l'offre |
| Confusion entre approval et authentification forte du paiement | Les deux restent distinctes : l'approval porte sur la réservation, l'authentification du paiement reste du ressort du PSP quand elle s'applique |

## Conditions de réexamen

- Si le taux d'abandon à l'étape d'approval dépasse un seuil fixé avec le produit, étudier une approval groupée (un voyage complet) ou des seuils de montant, sans jamais la retirer pour une écriture irréversible.
- Si les clients MCP ciblés supportent une elicitation qui redirige vers une page de la plateforme, réexaminer l'option C comme canal de l'option D.
- Si l'identity provider ne propose pas CIBA, documenter le canal de repli retenu dans un ADR complémentaire.

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat de `create_booking`.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : l'approval service et l'idempotency store.
- [Sécurité et délégation](../cas-usage-voyage/securite.md)
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)
- [Threat model du cas voyage](./threat-model-voyage.md)
- [Portfolio](./index.md)

## Sources

- Spécification MCP, elicitation et annotations d'outils : <https://modelcontextprotocol.io/specification>
- OpenID Connect Client-Initiated Backchannel Authentication (CIBA) : <https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html>
- OWASP Top 10 for LLM Applications (prompt injection) : <https://owasp.org/www-project-top-10-for-large-language-model-applications/>
