---
title: "ADR-002 : exposer la recherche et la réservation via MCP, REST ou A2A"
sidebar_label: "ADR-002 : MCP, REST ou A2A"
sidebar_position: 3
description: "Décision : un MCP server pour les assistants, l'API REST conservée pour les partenaires, sur le même noyau applicatif ; A2A différé au servicing."
---

# ADR-002 : exposer la recherche et la réservation via MCP, REST ou A2A

Cet ADR décide par quel protocole la plateforme de voyage expose la recherche et la réservation aux assistants IA : MCP, REST, A2A, ou une combinaison.

| En-tête | |
| --- | --- |
| Statut | Accepté |
| Date | 2026-12-08 |
| Décideurs | Architecte solution |
| ADR liés | [ADR-001](./adr-001-agent-ou-workflow.md) (fonde), [ADR-003](./adr-003-approval-hors-modele.md) (dépend de) |

:::tip En bref
- **Décision** : un MCP server par domaine pour les assistants IA, l'API REST conservée pour les partenaires et les applications, les deux comme adapters d'un même noyau applicatif.
- A2A est différé : il vise des **missions** (rebooking après perturbation), pas des fonctions comme search ou booking.
- Le protocole ne porte aucune garantie de sécurité métier : approval, idempotence et règles restent côté serveur, identiques sur les deux surfaces.
- Écart faible avec « REST seule » : la décision parie sur l'adoption de MCP par les assistants, et le dit.
:::

## Contexte et forces en présence

L'[ADR-001](./adr-001-agent-ou-workflow.md) fixe ce qui est exposé : deux lectures (`search_offers`, `reprice_offer`) et une écriture (`create_booking`) qui déclenche un workflow. Reste à choisir **comment** l'exposer.

| Force | Conséquence pour la décision |
| --- | --- |
| Les assistants du marché découvrent et appellent des outils ; MCP standardise cette découverte (`tools/list`, `tools/call`) | Sans MCP, chaque assistant demande une intégration spécifique |
| La plateforme a déjà une API REST utilisée par des partenaires (OTA, TMC) et ses propres applications | La retirer casse des intégrations existantes qui ne sont pas des agents |
| Un agent lit la description d'un outil pour le choisir ; une API REST décrit des endpoints | Un miroir d'endpoints pousse l'agent à deviner l'ordre des appels (voir [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)) |
| Les annotations MCP (`destructiveHint`, `readOnlyHint`) sont des indications pour le client, pas des garanties | La plateforme ne peut pas compter sur le client pour bloquer une écriture : l'approval reste côté serveur |
| A2A délègue une mission à un agent opaque qui raisonne | Exposer A2A suppose que la plateforme fasse tourner son propre agent, avec son coût et son non-déterminisme |
| La spécification MCP évolue vite (transports, autorisation) | Le coût de suivi des versions est un coût récurrent |

## Options considérées

### Option A : API REST seule, décrite en OpenAPI

| Avantages | Inconvénients |
| --- | --- |
| Existe déjà ; outillage, sécurité OAuth et exploitation maîtrisés | Pas de découverte standard par les assistants ; une intégration par assistant |
| Contrat stable, versionnement connu | Les endpoints reflètent le découpage technique, pas des capacités métier pour un agent |
| Aucune nouvelle brique à opérer | Les descriptions OpenAPI ne disent ni quand ne pas appeler, ni les effets de bord, ni l'enchaînement attendu |

### Option B : MCP server seul, l'API REST partenaire gelée

| Avantages | Inconvénients |
| --- | --- |
| Une seule surface d'exposition à concevoir pour les agents | Les partenaires non agentiques doivent migrer ou rester sur une API gelée |
| Outils pensés comme capacités métier, avec descriptions et annotations | Spécification jeune, support inégal selon les clients (transport, autorisation) |
| Découverte native par les assistants compatibles | Tout le trafic programmatique passe par un protocole conçu pour les agents |

### Option C : A2A, un agent de plateforme exposé aux assistants

| Avantages | Inconvénients |
| --- | --- |
| Opacité : la logique métier et les outils internes restent privés | La plateforme doit construire, évaluer et payer son propre agent (tokens, latence) |
| L'état `input-required` porte naturellement le human-in-the-loop | Une recherche ou une réservation est une **fonction**, pas une mission : un agent intermédiaire ajoute un raisonnement sans valeur |
| Adapté aux missions longues avec jugement | Débogage et rejeu plus difficiles : deux agents raisonnent en série |

### Option D : MCP et REST sur le même noyau, A2A différé (retenue)

Le noyau applicatif (cas d'usage search, reprice, booking) est unique. Le MCP server et l'API REST en sont deux **adapters** au sens de l'[architecture hexagonale](../conception/architecture-hexagonale.md). A2A sera étudié pour le servicing (rebooking après un vol annulé, voir [A2A](../protocoles/a2a.md)).

[![Diagramme de containers : dans l'organisation A, l'Assistant (container agent, A2A client) et deux outils, Agenda et Travel policy ; dans l'organisation B, opaque, le Remote agent (container agent, A2A server) et trois outils internes, Availability, Pricing et Ticketing. L'Assistant appelle ses outils en MCP, le Remote agent appelle les siens en MCP ou REST, l'Assistant délègue une mission au Remote agent en A2A, qui lui renvoie des task states et un artifact](/img/schemas/a2a-mcp.drawio.svg)](pathname:///img/schemas/a2a-mcp.drawio.svg)

*Diagramme de containers C4 : MCP entre un agent et des outils, A2A entre agents ; search et booking sont des outils, le rebooking est une mission.*

| Avantages | Inconvénients |
| --- | --- |
| Les assistants ont des outils agent-ready, les partenaires gardent leur API | Deux surfaces à versionner, documenter et tester |
| Règles, idempotence et approval implémentées une fois, dans le noyau | Risque de divergence si un adapter contient de la logique métier |
| A2A reste possible là où il apporte du jugement, sans le payer partout | Coût de suivi de la spécification MCP |

## Tableau de décision

Notes de 1 (mauvais) à 5 (bon). Pour l'effort et le coût, 5 signifie « faible ».

| Critère | Poids | A. REST seule | B. MCP seul | C. A2A | D. MCP + REST |
| --- | --- | --- | --- | --- | --- |
| Portée : assistants et partenaires | 30 % | 2 | 4 | 2 | 5 |
| Sécurité et contrôle côté plateforme | 25 % | 4 | 4 | 3 | 4 |
| Effort et time-to-market | 15 % | 5 | 3 | 2 | 3 |
| Maturité de l'écosystème | 15 % | 5 | 3 | 3 | 4 |
| Coût d'exploitation | 15 % | 5 | 4 | 2 | 3 |
| **Score pondéré (sur 5)** | | **3,85** | **3,70** | **2,40** | **4,00** |

Lecture : l'écart entre D et A est faible. Il repose presque entièrement sur le critère de portée, c'est-à-dire sur un pari : que les assistants du marché passent par MCP pour accéder aux plateformes de voyage. La sécurité est notée de la même façon pour A, B et D, parce qu'elle ne dépend pas du protocole : elle vit dans le noyau (scopes, approval, idempotence). C est pénalisé par son coût et par l'inadéquation entre une mission et une simple fonction.

## Décision

La plateforme expose la recherche et la réservation aux assistants IA par **un MCP server par domaine**, en Streamable HTTP, avec les tool contracts de la fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md). L'**API REST existante est conservée** pour les partenaires et les applications. MCP et REST sont deux adapters d'un **même noyau applicatif**, qui porte seul les règles métier, l'idempotence et l'approval. **A2A est différé** et sera réexaminé pour les missions de servicing.

## Conséquences

**Positives**

- Un assistant compatible MCP découvre les capacités sans intégration spécifique.
- Les partenaires existants ne sont pas impactés.
- Une règle métier corrigée l'est pour les deux surfaces à la fois.
- La sécurité est homogène : même validation de token, mêmes scopes (`trips.read`, `trips.book`) des deux côtés.

**Négatives**

- Deux contrats à versionner : une évolution du noyau demande un changement d'outil MCP et une nouvelle version d'API.
- Le catalogue d'outils MCP devient une contrainte de taille à surveiller (voir l'encadré de la fiche [Agent ou workflow](../fondamentaux/agent-ou-workflow.md)).
- L'équipe doit suivre les évolutions de la spécification MCP et le support réel de chaque assistant.

**Risques**

| Risque | Mitigation |
| --- | --- |
| De la logique métier glisse dans le MCP server (un handler qui « arrange » un prix) | Revue : un handler valide, mappe et délègue, rien de plus ; tests de contrat partagés entre les deux adapters |
| Un client MCP ignore les annotations et auto-approuve `create_booking` | Sans effet : l'approval est exigée côté serveur ([ADR-003](./adr-003-approval-hors-modele.md)) |
| Un assistant cible ne supporte pas le flux d'autorisation MCP attendu | Matrice de compatibilité par assistant, tenue à jour ; REST comme repli pour un partenaire intégrateur |

## Conditions de réexamen

- Si le trafic MCP reste marginal par rapport au trafic REST des partenaires sur une période fixée avec le produit, réexaminer le coût de la surface MCP.
- Si un partenaire ou un assistant demande à déléguer une **mission** (rebooking, réclamation) plutôt qu'à appeler une fonction, ouvrir un ADR sur A2A pour ce périmètre.
- Si la spécification MCP introduit un changement incompatible sur le transport ou l'autorisation, réévaluer l'effort de suivi.

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : les tool contracts exposés.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : le MCP server comme anti-corruption layer.
- [A2A](../protocoles/a2a.md) : quand une mission justifie un agent distant.
- [Architecture hexagonale](../conception/architecture-hexagonale.md)
- [Architecture C4 du cas voyage](../cas-usage-voyage/architecture.md)
- [Portfolio](./index.md)

## Sources

- Spécification MCP : <https://modelcontextprotocol.io/specification>
- Spécification A2A : <https://google-a2a.github.io/A2A/specification>
- OpenAPI Specification : <https://spec.openapis.org/oas/latest.html>
