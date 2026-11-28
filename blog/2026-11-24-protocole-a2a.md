---
slug: protocole-a2a
title: "Le protocole A2A : quand un agent confie une mission à un autre agent"
description: "A2A permet à un agent IA de déléguer une mission à un agent d'une autre organisation sans voir ses outils. Briques, lien avec MCP, sécurité, limites."
authors: [mohamed]
tags: [a2a, mcp, agents, securite, voyage]
---

Un vol Paris–New York est annulé. Le voyageur a un assistant IA d'entreprise, la plateforme de distribution du voyage a un agent spécialisé dans les perturbations. Les deux savent raisonner, chacun dans son coin. Comment le premier confie-t-il le rebooking au second, sans que l'un voie les outils et les règles de l'autre ?

C'est exactement le problème que traite A2A (Agent2Agent) : le protocole ouvert qui permet à un agent IA de confier une mission à un autre agent, sans connaître ses outils ni sa logique interne.

Aujourd'hui, chaque assistant (Copilot, ChatGPT, Gemini, l'agent maison d'une compagnie aérienne) vit dans son silo. Il sait appeler des outils, mais pas déléguer un problème entier à un agent spécialisé tenu par une autre organisation. MCP a standardisé la connexion entre un agent et ses outils ; A2A standardise la connexion entre agents.

Ce billet relève du sujet « A2A et interopérabilité entre agents » de la [carte des sujets](/parcours/carte-des-sujets), et je l'illustre avec le [cas d'usage voyage](/parcours/cas-usage-voyage).

<!-- truncate -->

## Un protocole né chez Google, consolidé en open source

A2A est un protocole applicatif au-dessus de HTTP(S). Il définit comment un agent en découvre un autre, lui envoie une mission et suit son exécution jusqu'au résultat.

Il a été lancé par Google en 2025, puis confié à une gouvernance ouverte sous l'égide de la Linux Foundation. En août 2025, l'Agent Communication Protocol (ACP) d'IBM a fusionné avec A2A au lieu de rester concurrent. Plus de 150 organisations soutiennent aujourd'hui le protocole.

La version 1.0 ajoute trois choses : la signature des Agent Cards (JWS), une version de protocole par interface pour la rétrocompatibilité, et le multi-tenant natif. Côté transport, le même contrat existe en JSON-RPC, en gRPC et en HTTP/REST, avec des SDK officiels, notamment en Python, Go et Java.

Le principe fondateur, c'est l'**opacité**. L'agent distant ne révèle ni ses outils, ni ses prompts, ni sa mémoire : il expose ce qu'il sait faire et rend un résultat. C'est ce qui permet à deux organisations de collaborer sans exposer leur logique métier.

## Cinq notions suffisent

A2A tient en cinq notions : un serveur, un client, une carte, une tâche et ses messages.

**Le serveur A2A (remote agent).** C'est un service HTTP ou gRPC qui enveloppe un agent : un LLM, une boucle de raisonnement, ses outils et ses règles. Il publie sa carte, reçoit les missions, authentifie chaque requête et gère l'état des tâches. Pour un développeur Spring, je le décrirais comme un contrôleur au contrat standardisé, devant un service qui raisonne au lieu d'exécuter du code déterministe.

**Le client A2A.** C'est l'application ou l'agent qui délègue. Il lit la carte, envoie un message et suit la tâche.

**L'Agent Card.** C'est la carte de visite JSON de l'agent : identité, version, skills, endpoints, schémas d'authentification exigés. Elle est publiée sur un chemin `.well-known` ou fournie par un registre. Une version étendue peut être servie aux clients authentifiés.

**La Task.** C'est l'unité de travail, avec un cycle de vie simple :

1. `submitted` : la mission est reçue ;
2. `working` : l'agent travaille ;
3. `input-required` : l'agent a besoin d'une décision ou d'une information pour continuer ;
4. `completed`, `failed` ou `canceled` : état final.

L'état `input-required` est, à mes yeux, la pièce la plus intéressante. C'est le mécanisme naturel du human-in-the-loop : l'agent distant s'arrête et demande, au lieu de décider à la place de l'utilisateur.

**Messages, Parts et Artifacts.** Les échanges sont des messages composés de parts (texte, fichier, données structurées). Le résultat est un artifact, par exemple un nouveau PNR. Un `contextId` regroupe plusieurs tâches d'une même conversation.

Reste la question des tâches longues. Le client peut suivre la tâche en streaming ou recevoir des notifications push : il n'a pas besoin de rester connecté pendant une tâche de vingt minutes.

## A2A ou MCP : une fonction ou une mission ?

MCP relie un agent à des outils ; A2A relie un agent à un autre agent. Les deux ne sont pas concurrents. En production, un serveur A2A utilise d'ailleurs souvent MCP ou REST pour accéder à ses propres outils.

[![Deux agents reliés entre eux par A2A, chacun relié à ses propres outils par MCP](/img/schemas/a2a-mcp.drawio.svg)](pathname:///img/schemas/a2a-mcp.drawio.svg)

*A2A entre les agents, MCP entre chaque agent et ses outils.*

| | MCP | A2A |
| --- | --- | --- |
| Ce qui est exposé | Des outils, ressources, prompts | Un agent et ses skills |
| Ce qu'on délègue | Une fonction : chercher, tarifer, réserver | Une mission : régler un problème |
| Qui raisonne | Le client | Le serveur |
| Déterminisme | Entrée et sortie typées | L'agent juge et peut négocier |
| Durée type | Quelques secondes | Minutes ou heures, avec allers-retours |
| Visibilité interne | Le client voit les outils | L'agent distant est opaque |
| Analogie | Une boîte à outils | Un collègue derrière un guichet |

La règle de décision que je retiens : si c'est une fonction, c'est un outil MCP. Si c'est une mission qui demande du jugement, de la durée ou un dialogue, c'est A2A.

## Le vol annulé, étape par étape

Revenons au vol Paris–New York du salarié. Son assistant d'entreprise délègue le rebooking, via A2A, à l'agent de gestion des perturbations d'une plateforme de distribution du voyage.

[![Diagramme de séquence en 11 étapes entre le voyageur, son assistant (client A2A), l'agent de perturbations du distributeur (serveur A2A) et ses outils internes, ces deux derniers étant opaques pour l'assistant](/img/schemas/a2a-vol-annule.drawio.svg)](pathname:///img/schemas/a2a-vol-annule.drawio.svg)

*Les 11 étapes du rebooking : lecture de la carte, envoi du PNR, recherche d'options, choix du voyageur, réservation et PNR final.*

L'assistant lit d'abord l'Agent Card (1), puis envoie un message avec le PNR (2). L'agent du distributeur répond que la tâche est en cours (3), interroge ses outils internes sur la disponibilité, les tarifs et la politique (4) et obtient deux options valides (5).

L'étape 6 est le point clé. Avant d'engager le voyageur, l'agent passe en `input-required` et laisse la décision à l'humain. L'assistant propose A ou B au voyageur (7), qui choisit A (8). L'assistant transmet ce choix (9), l'agent réserve et émet le billet (10), puis clôt la tâche en `completed` avec le nouveau PNR (11).

À aucun moment l'assistant ne voit les outils internes du distributeur : il reçoit des états de tâche et un résultat. Et les deux protocoles coexistent : A2A entre l'assistant et le distributeur, MCP ou REST derrière l'agent du distributeur.

## Sécurité : A2A authentifie, il n'autorise pas

A2A dit comment s'authentifier, pas ce que l'agent a le droit de faire. L'autorisation reste à la charge de l'architecture, et c'est là que le travail commence vraiment.

**Une authentification déclarée.** La carte annonce les schémas acceptés : OAuth 2, OpenID Connect, clé d'API, mTLS (que je détaille dans [le billet sur mTLS](./2026-11-28-mtls.md)). Le serveur doit authentifier chaque requête et appliquer le moindre privilège.

**Des cartes signées.** Depuis la v1.0, une carte peut être signée (JWS). Le client vérifie ainsi qu'il parle bien à l'agent du distributeur, et pas à un imposteur.

**La propagation de l'identité.** C'est le vrai problème : agir au nom de l'utilisateur final à travers une chaîne d'agents. La réponse passe par le token exchange (RFC 8693), avec à chaque saut un jeton court, restreint par audience (RFC 8707) et par scope. Aucun agent ne reçoit le jeton complet de l'utilisateur.

**Les actions engageantes.** Paiement, réservation ou remboursement passent par `input-required`, puis par une confirmation hors du modèle : une interface, ou un flux asynchrone de type CIBA.

**La prompt injection.** Un message A2A est une donnée venue d'un tiers. L'agent qui le reçoit ne lui donne jamais plus de droits que ceux du jeton qui l'accompagne.

**La traçabilité.** Un identifiant de corrélation suit la mission de bout en bout, pour reconstruire qui a décidé quoi, au nom de qui.

## Quand l'utiliser, quand l'éviter

A2A se justifie quand l'autonomie de l'agent distant apporte une valeur qu'un appel d'outil ne donne pas. Concrètement, il est pertinent quand :

- la mission franchit une frontière d'organisation et chacun veut garder sa logique métier privée ;
- le travail demande du jugement : arbitrer entre options, appliquer des politiques complexes ;
- la tâche dure longtemps ou nécessite des allers-retours avec l'humain ;
- l'agent distant a une expertise ou des données que l'appelant n'a pas.

À l'inverse, je l'éviterais quand l'opération est déterministe et typée (annuler une réservation, lire un statut) : un outil MCP ou une API suffit. Même chose quand la latence compte, puisque chaque saut ajoute un raisonnement de LLM, ou quand on veut pouvoir rejouer et déboguer précisément un parcours.

### L'anti-pattern : le maillage indiscriminé

Les acteurs du voyage envisagent des « agent mesh », avec A2A en interne et, quand c'est stratégique, en externe. Le risque n'est pas le maillage lui-même. C'est de transformer chaque micro-service en agent : latence, coût en tokens et non-déterminisme explosent, et le débogage devient très difficile.

Un bon maillage garde des outils déterministes à la base. Il ne fait un agent que là où les données propriétaires, les droits ou l'expertise métier comptent.

## Ce que j'en retiens

A2A est la couche qui manquait pour que des agents d'organisations différentes coopèrent sans exposer leur logique interne. Il complète MCP au lieu de le remplacer : MCP pour les outils, A2A pour les missions.

Pour une plateforme de distribution du voyage, l'enjeu est double. Il faut exposer des agents spécialisés (perturbations, réclamations, voyage d'affaires) aux assistants du marché, tout en restant le système de référence qui garantit les règles tarifaires, la sécurité et la traçabilité. Le rôle de l'architecte, c'est de trancher, frontière par frontière, entre outil et agent.

## Sources

- [What's new in A2A v1.0](https://github.com/a2aproject/A2A/blob/main/docs/whats-new-v1.md)
- [A2A v1.0: a builder's guide, part 1 (Agentic AI Foundation)](https://aaif.io/blog/a2a-v1-0-a-builder-s-guide-part-1-discovery-tasks-and-clients)
- [Spécification A2A](https://google-a2a.github.io/A2A/specification)

Pour aller plus loin, la liste complète est dans les [références du parcours](/parcours/references).
