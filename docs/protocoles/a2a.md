---
title: A2A (Agent2Agent)
sidebar_label: A2A (Agent2Agent)
sidebar_position: 3
description: "Protocole ouvert qui permet à un agent IA de déléguer une mission à un agent d'une autre organisation sans voir ses outils ni sa logique interne."
---

# A2A (Agent2Agent)

A2A (Agent2Agent) est le protocole ouvert qui permet à un agent IA de confier une mission à un autre agent, sans connaître ses outils ni sa logique interne.

:::tip En bref
- MCP standardise la connexion entre un agent et ses outils ; A2A standardise la connexion entre agents.
- Principe fondateur : l'opacité. Le remote agent expose ce qu'il sait faire et rend un résultat, sans révéler ses outils, ses prompts ni sa mémoire.
- Cinq notions : A2A server, A2A client, Agent Card, Task, Messages (avec Parts et Artifacts).
- L'état `input-required` d'une Task est le mécanisme naturel du human-in-the-loop.
- A2A authentifie, il n'autorise pas : l'autorisation reste à la charge de l'architecture.
:::

## Problème traité

Chaque assistant (Copilot, ChatGPT, Gemini, l'agent maison d'une compagnie aérienne) vit dans son silo. Il sait appeler des outils, mais pas déléguer un problème entier à un agent spécialisé tenu par une autre organisation. A2A comble ce manque.

## Origine et état du protocole

- **Nature** : protocole applicatif au-dessus de HTTP(S). Il définit comment un agent en découvre un autre, lui envoie une mission et suit son exécution jusqu'au résultat.
- **Origine** : lancé par Google en 2025, puis confié à une gouvernance ouverte sous l'égide de la Linux Foundation.
- **Fusion** : en août 2025, l'Agent Communication Protocol (ACP) d'IBM a fusionné avec A2A au lieu de rester concurrent.
- **Soutien** : plus de 150 organisations.
- **Version 1.0** : trois ajouts.
  - la signature des Agent Cards (JWS) ;
  - une version de protocole par interface, pour la rétrocompatibilité ;
  - le multi-tenant natif.
- **Bindings** : le même contrat existe en JSON-RPC, en gRPC et en HTTP/REST.
- **SDK officiels** : notamment en Python, Go et Java.

## Principe d'opacité

Le remote agent ne révèle ni ses outils, ni ses prompts, ni sa mémoire : il expose ce qu'il sait faire et rend un résultat. C'est ce qui permet à deux organisations de collaborer sans exposer leur logique métier.

## Les briques

### A2A server (remote agent)

Service HTTP ou gRPC qui enveloppe un agent : un LLM, une boucle de raisonnement, ses outils et ses règles. Il :

- publie son Agent Card ;
- reçoit les missions ;
- authentifie chaque requête ;
- gère l'état des Tasks.

Analogie pour un développeur Spring : un controller au contrat standardisé, devant un service qui raisonne au lieu d'exécuter du code déterministe.

### A2A client

Application ou agent qui délègue. Il lit l'Agent Card, envoie un Message et suit la Task.

### Agent Card

Carte de visite JSON de l'agent : identité, version, skills, endpoints, *security schemes* exigés.

- Publiée sur un chemin `.well-known` ou fournie par un registry.
- Une *extended Agent Card* peut être servie aux clients authentifiés.

### Task et son cycle de vie

La Task est l'unité de travail.

| État | Signification |
| --- | --- |
| `submitted` | La mission est reçue. |
| `working` | L'agent travaille. |
| `input-required` | L'agent a besoin d'une décision ou d'une information pour continuer. |
| `completed`, `failed`, `canceled` | État final. |

`input-required` est la pièce la plus intéressante du cycle : le remote agent s'arrête et demande, au lieu de décider à la place de l'utilisateur. C'est le mécanisme naturel du human-in-the-loop.

### Messages, Parts et Artifacts

- Les échanges sont des **Messages** composés de **Parts** : texte, fichier, données structurées.
- Le résultat est un **Artifact**, par exemple un nouveau PNR.
- Un `contextId` regroupe plusieurs Tasks d'une même conversation.

### Long-running tasks

Le client suit la Task en streaming ou reçoit des push notifications. Il n'a pas besoin de rester connecté pendant une Task de vingt minutes.

| Mode de suivi | Compromis | Quand |
| --- | --- | --- |
| Streaming ou push notifications | Le streaming donne chaque changement d'état en direct, mais exige une connexion ouverte que le client doit savoir reprendre après une coupure. Les push notifications libèrent le client, mais demandent un webhook exposé, authentifié des deux côtés, et une relecture de la Task, car une notification peut se perdre ou arriver en double. | Streaming pour une Task de quelques minutes suivie en direct par un utilisateur ; push pour une Task de plusieurs heures ou un client qui ne reste pas connecté (backend, mobile). |

## A2A et MCP

MCP relie un agent à des outils ; A2A relie un agent à un autre agent. Les deux ne sont pas concurrents. En production, un A2A server utilise souvent MCP ou REST pour accéder à ses propres outils.

[![Diagramme de containers : dans l'organisation A, l'Assistant (container agent, A2A client) et deux outils, Agenda et Travel policy ; dans l'organisation B, opaque, le Remote agent (container agent, A2A server) et trois outils internes, Availability, Pricing et Ticketing. L'Assistant appelle ses outils en MCP, le Remote agent appelle les siens en MCP ou REST, l'Assistant délègue une mission au Remote agent en A2A, qui lui renvoie des task states et un artifact](/img/schemas/a2a-mcp.drawio.svg)](pathname:///img/schemas/a2a-mcp.drawio.svg)

*Diagramme de containers C4 : A2A entre les agents, MCP entre chaque agent et ses outils.*

| | MCP | A2A |
| --- | --- | --- |
| Ce qui est exposé | Des outils, ressources, prompts | Un agent et ses skills |
| Ce qu'on délègue | Une fonction : search, pricing, booking | Une mission : régler un problème |
| Qui raisonne | Le client | Le serveur |
| Déterminisme | Entrée et sortie typées | L'agent juge et peut négocier |
| Durée type | Quelques secondes | Minutes ou heures, avec allers-retours |
| Visibilité interne | Le client voit les outils | Le remote agent est opaque |
| Analogie | Une boîte à outils | Un collègue derrière un guichet |

**Règle de décision** : une fonction relève d'un outil MCP. Une mission qui demande du jugement, de la durée ou un dialogue relève d'A2A.

## Exemple : un vol annulé

Un vol Paris–New York est annulé. L'assistant d'entreprise du voyageur (A2A client) délègue le rebooking, via A2A, au *Disruption agent* (agent spécialisé dans les vols perturbés) d'une plateforme de distribution du voyage (A2A server).

[![Diagramme dynamique en style séquence : le Voyageur (personne), l'Assistant (container agent, A2A client), puis, dans le distributeur opaque pour l'assistant, le Disruption agent (container agent, A2A server) et les Internal tools (MCP, REST). 1 l'Assistant lit l'Agent Card, 2 envoie SendMessage avec le PNR, 3 le Disruption agent répond task working, 4 interroge availability, pricing et policy, 5 les outils renvoient deux options valides, 6 le Disruption agent passe la Task en input-required (A ou B), 7 l'Assistant propose A ou B au Voyageur, 8 le Voyageur choisit A, 9 l'Assistant envoie SendMessage avec le choix A, 10 le Disruption agent lance booking et ticketing, 11 il clôt la Task en completed avec l'artifact (PNR)](/img/schemas/a2a-vol-annule.drawio.svg)](pathname:///img/schemas/a2a-vol-annule.drawio.svg)

*Diagramme dynamique C4 : les 11 étapes du rebooking, lecture de l'Agent Card, envoi du PNR, search des options, choix du voyageur, booking et PNR final.*

1. L'assistant lit l'Agent Card du Disruption agent.
2. L'assistant envoie un message avec le PNR.
3. Le Disruption agent répond que la Task est en cours.
4. Le Disruption agent interroge ses outils internes : disponibilité, pricing, travel policy.
5. Il obtient deux options valides.
6. Avant d'engager le voyageur, il passe la Task en `input-required`.
7. L'assistant propose l'option A ou B au voyageur.
8. Le voyageur choisit A.
9. L'assistant transmet ce choix.
10. Le Disruption agent fait le booking et le ticketing.
11. Il clôt la Task en `completed` avec le nouveau PNR.

**Rôle de `input-required`** : l'étape 6 est le point clé. L'agent laisse la décision à l'humain avant toute action engageante.

À aucun moment l'assistant ne voit les outils internes du distributeur : il reçoit des états de Task et un résultat. Les deux protocoles coexistent : A2A entre l'assistant et le distributeur, MCP ou REST derrière le Disruption agent.

## Sécurité et gouvernance

A2A dit comment s'authentifier, pas ce que l'agent a le droit de faire. L'autorisation reste à la charge de l'architecture.

| Sujet | Mesure |
| --- | --- |
| Authentification déclarée | L'Agent Card annonce les security schemes acceptés : OAuth 2, OpenID Connect, API key, mTLS. Le serveur authentifie chaque requête et applique le least privilege. |
| Agent Cards signées | Depuis la v1.0, une Agent Card peut être signée (JWS). Le client vérifie qu'il parle au bon agent, et pas à un imposteur. |
| Propagation de l'identité | Agir au nom de l'utilisateur final à travers une chaîne d'agents. Réponse : token exchange (RFC 8693), avec à chaque saut un short-lived token restreint par audience (RFC 8707) et par scope. Aucun agent ne reçoit le token complet de l'utilisateur. |
| Actions engageantes | Paiement, réservation ou remboursement passent par `input-required`, puis par une confirmation hors du modèle : une interface, ou un flux asynchrone de type CIBA. |
| Prompt injection | Un message A2A est une donnée venue d'un tiers. L'agent qui le reçoit ne lui donne jamais plus de droits que ceux du token qui l'accompagne. |
| Traçabilité | Un correlation ID suit la mission de bout en bout, pour reconstruire qui a décidé quoi, au nom de qui. |

La propagation de l'identité est le vrai problème : c'est là que le travail d'architecture commence.

## Quand l'utiliser, quand l'éviter

A2A se justifie quand l'autonomie du remote agent apporte une valeur qu'un tool call ne donne pas.

| Utiliser A2A quand… | Éviter A2A quand… |
| --- | --- |
| La mission franchit une frontière d'organisation et chacun veut garder sa logique métier privée. | L'opération est déterministe et typée (annuler une réservation, lire un statut) : un outil MCP ou une API suffit. |
| Le travail demande du jugement : arbitrer entre options, appliquer des politiques complexes. | La latence compte : chaque saut ajoute un raisonnement de LLM. |
| La tâche dure longtemps ou nécessite des allers-retours avec l'humain. | Il faut pouvoir rejouer et déboguer précisément un parcours. |
| Le remote agent a une expertise ou des données que l'appelant n'a pas. | |

## Anti-pattern : le mesh indiscriminé

Les acteurs du voyage envisagent des agent mesh, avec A2A en interne et, quand c'est stratégique, en externe.

- **Le risque** n'est pas le mesh lui-même, mais la transformation de chaque microservice en agent : latence, coût en tokens et non-déterminisme explosent, et le débogage devient très difficile.
- **La bonne pratique** : garder des outils déterministes à la base, et ne faire un agent que là où les données propriétaires, les droits ou l'expertise métier comptent.

## Application : assistant de voyage

- A2A est la couche qui permet à des agents d'organisations différentes de coopérer sans exposer leur logique interne. Il complète MCP : MCP pour les outils, A2A pour les missions.
- Pour une plateforme de distribution du voyage, l'enjeu est double :
  - exposer des agents spécialisés (disruption, réclamations, business travel) aux assistants du marché ;
  - rester le system of record qui garantit les fare rules, la sécurité et la traçabilité.
- Le rôle de l'architecte : trancher, frontière par frontière, entre outil et agent.

## Pièges

- **Un outil déguisé en agent.** Exposer en A2A une opération déterministe (lire un statut, annuler un PNR) ajoute la latence, le coût et le non-déterminisme d'un modèle. Un outil MCP ou une API suffit.
- **Confondre authentification et autorisation.** Un token valide ne dit pas ce que le client a le droit de demander. Le remote agent contrôle le scope de chaque skill.
- **Transmettre le token complet de l'utilisateur au remote agent.** Un agent compromis agit avec tous ses droits. Token exchange par saut, avec audience et scope restreints.
- **Un remote agent qui engage l'utilisateur sans `input-required`.** La décision humaine disparaît de la chaîne. Toute action engageante passe par `input-required`, puis par une confirmation hors du modèle.
- **Lire un Message comme une instruction.** C'est une donnée venue d'un tiers, donc un vecteur de prompt injection ; elle ne donne aucun droit.
- **Faire confiance à une Agent Card non vérifiée.** Un imposteur peut publier la même carte. Signature vérifiée, ou registry maîtrisé.
- **Renvoyer une mission après un timeout sans relire la Task.** Deux Tasks, deux rebookings. Le client relit l'état de la Task existante avant toute nouvelle demande.
- **Seulement des notifications, sans relecture.** Une push notification perdue laisse le client sur un état faux. L'état de référence est celui de la Task, relu par le client.

## Questions d'architecte

1. **Outil MCP ou agent A2A pour le rebooking d'un vol annulé ?** A2A si la mission demande du jugement, des allers-retours avec le voyageur et franchit une frontière d'organisation ; MCP pour chaque opération typée derrière.
2. **Comment garantir que le remote agent n'engage pas le voyageur à sa place ?** `input-required` avant toute action engageante, puis une confirmation hors du modèle que le remote agent vérifie.
3. **Comment le remote agent sait-il au nom de qui il agit ?** Par un token obtenu par token exchange à chaque saut, limité en audience et en scope ; jamais par le contenu du message.
4. **Streaming ou push notifications pour une Task de plusieurs heures ?** Push, avec un webhook authentifié et une relecture de la Task à chaque notification ; le streaming suppose une connexion tenue pendant toute la durée.
5. **Comment auditer une mission sans voir les outils internes du remote agent ?** Par un correlation ID de bout en bout, les états de la Task et les Artifacts ; le détail interne reste dans l'audit du remote agent.

## Voir aussi

- [Agents et Kafka](../integration/agents-kafka.md) : le vol annulé comme événement.
- [Identité des agents et délégation](../securite-identite/identite-agents-delegation.md).
- [ADR-002 : MCP, REST ou A2A](../portfolio/adr-002-exposition-mcp-rest-a2a.md).
- [UCP (Universal Commerce Protocol)](ucp.md) : le commerce agentique, avec A2A comme l'un de ses transports.
- [ACP (Agentic Commerce Protocol)](acp.md) : l'autre standard du commerce agentique, centré sur le checkout et le paiement délégué.
- [mTLS](../securite-identite/mtls.md) : l'un des security schemes déclarables dans une Agent Card.
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md) : ce qui tourne à l'intérieur d'un A2A server.
- [Cas d'usage : assistant de voyage](../cas-usage-voyage/index.md)
- [Carte des sujets](../parcours/carte-des-sujets.md) : sujet « A2A et interopérabilité entre agents ».
- [Références](../parcours/references.md) : liste complète des sources.

## Sources

- [What's new in A2A v1.0](https://github.com/a2aproject/A2A/blob/main/docs/whats-new-v1.md)
- [A2A v1.0: a builder's guide, part 1 (Agentic AI Foundation)](https://aaif.io/blog/a2a-v1-0-a-builder-s-guide-part-1-discovery-tasks-and-clients)
- [Spécification A2A](https://google-a2a.github.io/A2A/specification)
