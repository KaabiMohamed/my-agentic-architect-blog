# Le protocole A2A : faire collaborer des agents IA

*24 novembre 2026 · sujet 11 (A2A et interopérabilité entre agents) de la [carte](../carte-des-sujets.md), cas d'usage [voyage](../cas-usage-voyage.md)*

A2A (Agent2Agent) est le protocole ouvert qui permet à un agent IA de confier une mission à un autre agent, sans connaître ses outils ni sa logique interne.

Aujourd'hui, chaque assistant (Copilot, ChatGPT, Gemini, l'agent maison d'une compagnie aérienne) vit dans son silo. Il sait appeler des outils, mais il ne sait pas déléguer un problème entier à un agent spécialisé tenu par une autre organisation. MCP a standardisé la connexion entre un agent et ses outils ; A2A standardise la connexion entre agents.

## Ce qu'est A2A

A2A est un protocole applicatif au-dessus de HTTP(S) qui définit comment un agent découvre un autre agent, lui envoie une mission et suit son exécution jusqu'au résultat.

- **Origine :** lancé par Google en 2025, puis confié à une gouvernance ouverte sous l'égide de la Linux Foundation.
- **Consolidation :** en août 2025, l'Agent Communication Protocol (ACP) d'IBM a fusionné avec A2A au lieu de rester concurrent. Plus de 150 organisations soutiennent le protocole.
- **Version 1.0 :** elle ajoute la signature des Agent Cards (JWS), une version de protocole par interface pour la rétrocompatibilité, et le multi-tenant natif.
- **Bindings :** le même contrat existe en JSON-RPC, en gRPC et en HTTP/REST. Il existe des SDK officiels, notamment Python, Go et Java.

Le principe fondateur est l'**opacité** : l'agent distant ne révèle ni ses outils, ni ses prompts, ni sa mémoire. Il expose ce qu'il sait faire et rend un résultat. C'est ce qui permet à deux organisations de collaborer sans exposer leur logique métier.

## Les briques du protocole

A2A tient en cinq notions : un serveur, un client, une carte, une tâche et ses messages.

**Serveur A2A (remote agent).** C'est un service HTTP ou gRPC qui enveloppe un agent : un LLM, une boucle de raisonnement, ses outils et ses règles. Il publie sa carte, reçoit les missions, authentifie chaque requête et gère l'état des tâches. Pour un développeur Spring, c'est un contrôleur au contrat standardisé devant un service qui raisonne au lieu d'exécuter du code déterministe.

**Client A2A.** C'est l'application ou l'agent qui délègue. Il lit la carte, envoie un message et suit la tâche.

**Agent Card.** C'est la carte de visite JSON de l'agent : identité, version, skills, endpoints, schémas d'authentification exigés. Elle est publiée sur un chemin `.well-known`, ou fournie par un registre. Une version étendue peut être servie aux clients authentifiés.

**Task.** C'est l'unité de travail, avec un cycle de vie :

1. `submitted` : la mission est reçue.
2. `working` : l'agent travaille.
3. `input-required` : l'agent a besoin d'une décision ou d'une information pour continuer.
4. `completed`, `failed` ou `canceled` : état final.

L'état `input-required` est le mécanisme naturel du human-in-the-loop : l'agent distant s'arrête et demande, au lieu de décider à la place de l'utilisateur.

**Messages, Parts et Artifacts.** Les échanges sont des messages composés de parts (texte, fichier, données structurées). Le résultat est un artifact, par exemple un nouveau PNR. Un `contextId` regroupe plusieurs tâches d'une même conversation.

**Tâches longues.** Le client peut suivre la tâche en streaming ou recevoir des notifications push. Il n'a pas besoin de rester connecté pendant une tâche de vingt minutes.

## A2A et MCP

MCP relie un agent à des outils ; A2A relie un agent à un autre agent. Les deux ne sont pas concurrents : en production, un serveur A2A utilise souvent MCP ou REST pour accéder à ses propres outils.

| | MCP | A2A |
| --- | --- | --- |
| Ce qui est exposé | Des outils, ressources, prompts | Un agent et ses skills |
| Ce qu'on délègue | Une fonction : chercher, tarifer, réserver | Une mission : régler un problème |
| Qui raisonne | Le client | Le serveur |
| Déterminisme | Entrée et sortie typées | L'agent juge et peut négocier |
| Durée type | Quelques secondes | Minutes ou heures, avec allers-retours |
| Visibilité interne | Le client voit les outils | L'agent distant est opaque |
| Analogie | Une boîte à outils | Un collègue derrière un guichet |

La règle de décision : si c'est une fonction, c'est un outil MCP ; si c'est une mission qui demande du jugement, de la durée ou un dialogue, c'est A2A.

## Cas concret : un vol annulé

Le vol Paris–New York d'un salarié est annulé : son assistant d'entreprise délègue le rebooking, via A2A, à l'agent de gestion des perturbations d'une plateforme de distribution du voyage.

```mermaid
sequenceDiagram
    participant V as Voyageur (humain)
    participant A as Assistant (client A2A)
    box Opaque pour l'assistant
    participant G as Disruption Agent (serveur A2A du distributeur)
    participant O as Outils internes (MCP · REST)
    end
    A->>G: 1 · lit l'Agent Card
    A->>G: 2 · SendMessage (PNR)
    G-->>A: 3 · task : working
    G->>O: 4 · dispo, tarifs, politique
    O-->>G: 5 · 2 options valides
    G->>A: 6 · input-required (A ou B)
    A->>V: 7 · propose A ou B
    V-->>A: 8 · choisit A
    A->>G: 9 · SendMessage (choix A)
    G->>O: 10 · réserve, émet billet
    G-->>A: 11 · completed + PNR
```

L'assistant ne voit jamais les outils internes du distributeur : il reçoit des états de tâche et un résultat. L'étape 6 est le point clé : avant d'engager le voyageur, l'agent passe en `input-required` et laisse la décision à l'humain.

Les deux protocoles coexistent : A2A entre l'assistant et le distributeur, MCP ou REST derrière l'agent du distributeur.

## Sécurité et gouvernance

A2A dit comment s'authentifier, pas ce que l'agent a le droit de faire : l'autorisation reste à la charge de l'architecture.

- **Authentification déclarée.** La carte annonce les schémas acceptés (OAuth 2, OpenID Connect, clé d'API, mTLS). Le serveur doit authentifier chaque requête et appliquer le moindre privilège.
- **Cartes signées.** Depuis la v1.0, une carte peut être signée (JWS). Le client vérifie qu'il parle bien à l'agent du distributeur et pas à un imposteur.
- **Propagation de l'identité.** Le vrai problème est d'agir au nom de l'utilisateur final à travers une chaîne d'agents. La réponse : token exchange (RFC 8693), avec à chaque saut un jeton court, restreint par audience (RFC 8707) et par scope. Aucun agent ne reçoit le jeton complet de l'utilisateur.
- **Actions engageantes.** Paiement, réservation ou remboursement passent par `input-required` puis une confirmation hors du modèle (interface ou flux asynchrone de type CIBA).
- **Prompt injection.** Un message A2A est une donnée venue d'un tiers. L'agent qui le reçoit ne lui donne jamais plus de droits que ceux du jeton qui l'accompagne.
- **Traçabilité.** Un identifiant de corrélation suit la mission de bout en bout, pour reconstruire qui a décidé quoi, au nom de qui.

## Quand l'utiliser, quand l'éviter

A2A se justifie quand l'autonomie de l'agent distant apporte une valeur qu'un appel d'outil ne donne pas.

Il est pertinent quand :

- la mission franchit une frontière d'organisation et chacun veut garder sa logique métier privée ;
- le travail demande du jugement : arbitrer entre options, appliquer des politiques complexes ;
- la tâche dure longtemps ou nécessite des allers-retours avec l'humain ;
- l'agent distant a une expertise ou des données que l'appelant n'a pas.

Il est à éviter quand :

- l'opération est déterministe et typée (annuler une réservation, lire un statut) : un outil MCP ou une API suffit ;
- la latence compte : chaque saut ajoute un raisonnement de LLM ;
- on veut pouvoir rejouer et déboguer précisément un parcours.

**L'anti-pattern à nommer : le maillage indiscriminé.** Les acteurs du voyage envisagent des « agent mesh », avec A2A en interne et, quand c'est stratégique, en externe. Le risque n'est pas le maillage, mais de transformer chaque micro-service en agent : latence, coût en tokens et non-déterminisme explosent, et le débogage devient très difficile. Un bon maillage garde des outils déterministes à la base et ne fait un agent que là où les données propriétaires, les droits ou l'expertise métier comptent.

## Conclusion

A2A est la couche qui manquait pour que des agents d'organisations différentes coopèrent sans exposer leur logique interne. Il complète MCP au lieu de le remplacer : MCP pour les outils, A2A pour les missions.

Pour une plateforme de distribution du voyage, l'enjeu est double. Il faut exposer des agents spécialisés (perturbations, réclamations, voyage d'affaires) aux assistants du marché, tout en restant le système de référence qui garantit les règles tarifaires, la sécurité et la traçabilité. L'architecte tranche, frontière par frontière, entre outil et agent.

## Sources

- [What's new in A2A v1.0](https://github.com/a2aproject/A2A/blob/main/docs/whats-new-v1.md)
- [A2A v1.0 : a builder's guide, part 1 — Agentic AI Foundation](https://aaif.io/blog/a2a-v1-0-a-builder-s-guide-part-1-discovery-tasks-and-clients)
- [Spécification A2A](https://google-a2a.github.io/A2A/specification)
