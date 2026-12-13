---
title: "Patterns multi-agent : router, supervisor, orchestrator-workers"
sidebar_label: Patterns multi-agent
sidebar_position: 12
description: "Prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer, supervisor, handoffs, swarm : quand plusieurs agents aident, et quand ils nuisent."
---

# Patterns multi-agent : router, supervisor, orchestrator-workers

Un système multi-agent répartit un travail entre plusieurs boucles de modèle, chacune avec son prompt, ses outils et son contexte ; un pattern multi-agent est une façon récurrente de décider **qui travaille ensuite et qui garde la main**.

:::tip En bref
- Le vocabulaire courant vient en partie d'Anthropic (*Building effective agents*) : prompt chaining, routing, parallelization, orchestrator-workers, evaluator-optimizer. Ce sont d'abord des **workflows** à plusieurs appels de modèle, pas forcément plusieurs agents.
- Les topologies proprement multi-agent ajoutent supervisor (hiérarchique), handoffs et swarm. La question qui les distingue : qui décide de la suite, et qui garde la conversation ?
- Le multi-agent aide pour séparer des contextes, spécialiser des prompts et des permissions, paralléliser une recherche. Il nuit par le coût, la latence, les erreurs qui se composent et le débogage.
- Commencer par un seul agent bien outillé, ou un workflow. Ajouter un agent quand un problème mesuré le justifie.
- Dans un domaine transactionnel, les agents **proposent** et un workflow déterministe **écrit**.
:::

## Le concept

### Les patterns de *Building effective agents*

Anthropic classe ces cinq patterns comme des workflows : le chemin est fixé par le code, même si chaque étape appelle un modèle. Seul l'orchestrator-workers laisse le modèle décider des sous-tâches.

| Pattern | Principe | Qui décide de la suite | Exemple voyage |
|---|---|---|---|
| Prompt chaining | une tâche découpée en étapes fixes ; un contrôle en code (*gate*) entre deux appels | le code | extraire les critères d'une demande, vérifier qu'ils sont complets, puis rédiger la question suivante |
| Routing | un classifier oriente l'entrée vers un traitement spécialisé | le classifier, puis le code | intention « nouvelle recherche », « modifier mon billet », « mon vol est annulé » |
| Parallelization | plusieurs appels en parallèle, puis agrégation ; soit des sous-tâches distinctes (*sectioning*), soit la même tâche plusieurs fois (*voting*) | le code | vérifier en parallèle la politique voyage, les bagages et le visa pour un itinéraire |
| Orchestrator-workers | un modèle découpe la tâche à l'exécution, délègue à des workers, synthétise | le modèle orchestrateur | chercher des alternatives à un vol annulé : le nombre et la nature des pistes dépendent du cas |
| Evaluator-optimizer | un modèle produit, un autre critique selon des critères, boucle bornée | le code (nombre d'itérations), le modèle évaluateur (acceptation) | rédiger un message de réacheminement, vérifié contre la politique de compensation |

### Les topologies multi-agent

| Topologie | Principe | Qui garde la conversation | Où on la trouve |
|---|---|---|---|
| Supervisor | un agent central délègue à des agents spécialisés, reçoit leur résultat et décide de la suite | le supervisor | pattern documenté par LangGraph (`langgraph-supervisor`) |
| Supervisor hiérarchique | des supervisors de supervisors, par équipe ou par domaine | le supervisor de tête | même famille, pour de grands périmètres |
| Agent comme outil | un agent est exposé comme un outil d'un autre agent ; il reçoit une tâche, rend un résultat | l'agent appelant | subagents de Claude Code (voir [Sessions et subagents](./sessions-et-subagents.md)), *agents as tools* de l'OpenAI Agents SDK |
| Handoffs | un agent **transfère** la conversation à un autre, qui continue avec l'utilisateur | l'agent qui a reçu la main | OpenAI Agents SDK : un handoff est présenté au modèle comme un outil `transfer_to_<agent>` |
| Swarm | pas de centre : chaque agent peut passer la main à un autre ; l'agent actif répond | l'agent actif | OpenAI Swarm (expérimental, éducatif), `langgraph-swarm` |

La différence entre **agent comme outil** et **handoff** est la plus importante en pratique. Dans le premier cas, l'agent appelant garde la conversation et reçoit un résultat ; dans le second, il disparaît de l'échange.

## Le problème résolu

Un agent unique avec beaucoup d'outils et un long system prompt finit par mal se comporter :

- **Sélection d'outils dégradée.** Avec des dizaines d'outils proches, le modèle choisit plus souvent le mauvais, ou le bon avec de mauvais arguments.
- **Contexte pollué.** Les résultats d'une recherche de vols restent dans le contexte quand l'utilisateur passe au remboursement (voir [Context engineering et RAG](./rag-context-engineering.md)).
- **Permissions mêlées.** Le même agent lit le catalogue public et modifie des dossiers : son périmètre est l'union de tout.
- **Prompt impossible à faire évoluer.** Une règle ajoutée pour le servicing dégrade la recherche, et l'eval ne le voit qu'après.

Séparer en plusieurs agents traite ces quatre problèmes : un contexte, un prompt, un jeu d'outils et des permissions par spécialité. Mais chaque séparation crée une **frontière** où l'information se perd et où il faut coordonner.

## Quand le multi-agent aide, quand il nuit

| Critère | Aide quand… | Nuit quand… |
|---|---|---|
| Contexte | les sous-tâches produisent beaucoup de matière dont seul un résumé sert (recherche large, lecture de documents) | les sous-tâches ont besoin du même contexte détaillé : chacune le reconstruit, ou décide sans lui |
| Spécialisation | les domaines ont des prompts, des outils et des règles très différents | la frontière entre domaines est floue : le routage hésite, les agents se renvoient la balle |
| Parallélisme | les sous-tâches sont indépendantes (pistes de recherche, vérifications) | les sous-tâches dépendent les unes des autres : le parallélisme produit des résultats incohérents |
| Coût | la valeur de la tâche justifie plusieurs boucles de modèle | volume élevé et marge faible : chaque agent ajoute ses tokens |
| Latence | le parallélisme réduit le temps total | chaque hop séquentiel ajoute un appel de modèle sur le chemin critique d'une conversation |
| Fiabilité | chaque agent est évalué séparément sur un périmètre étroit | les erreurs se composent : une petite erreur de routage puis une d'extraction donnent un échec fréquent de bout en bout |
| Débogage | chaque agent a sa trace, reliée par un identifiant de corrélation | les traces sont séparées, le « pourquoi » d'une décision est réparti entre plusieurs prompts |
| Sécurité | un agent exposé à du contenu non fiable n'a pas d'outil sensible | chaque canal entre agents devient une surface de prompt injection |

Deux retours publics bornent le débat. Anthropic décrit un système de recherche multi-agent qui gagne en qualité sur les questions larges et parallélisables, au prix d'une consommation de tokens bien supérieure à une conversation simple. Cognition défend la position inverse pour les tâches de développement : des agents qui travaillent en parallèle sans partager tout le contexte prennent des décisions incompatibles. Les deux convergent sur un point : le multi-agent convient à la **lecture parallèle**, beaucoup moins à l'**écriture coordonnée**.

:::caution À vérifier
Anthropic indique, pour son système de recherche, un ordre de grandeur d'environ quinze fois plus de tokens qu'une conversation. Ce chiffre vaut pour leur système et leur charge : le mesurer sur le sien avant de dimensionner un budget.
:::

## Comment ça marche

[![Huit patterns côte à côte : prompt chaining avec un gate en code entre deux appels, routing vers trois branches, parallelization avec découpage et agrégation en code, orchestrator-workers où le modèle décide des sous-tâches, evaluator-optimizer en boucle entre générateur et évaluateur, supervisor hiérarchique, handoffs où l'agent qui reçoit la main prend la conversation, et swarm sans centre](/img/schemas/patterns-multi-agent.drawio.svg)](pathname:///img/schemas/patterns-multi-agent.drawio.svg)

*Les patterns se distinguent par une question : qui décide de la suite, le code, un modèle central, ou l'agent actif ?*

### Communication entre agents

Les agents ne partagent rien par défaut : un modèle ne voit que son contexte. Quatre mécanismes, du plus couplé au plus découplé :

| Mécanisme | Ce qui circule | Couplage | Équivalent intégration | Quand |
|---|---|---|---|---|
| Appel d'outil (agent comme outil) | une tâche en entrée, un résultat en sortie | fort, synchrone | appel de service | sous-tâche bornée, résultat attendu dans le tour |
| État partagé | un état typé que chaque agent lit et enrichit (graphe, *blackboard*) | moyen | base partagée, mais avec un schéma et des reducers | agents d'un même graphe (voir [State graphs](./state-graphs-langgraph.md)) |
| Messages | des messages adressés à un agent ou publiés sur un canal | faible, souvent asynchrone | file, topic Kafka | traitements longs, déclenchés par des événements |
| A2A | une Task entre agents d'organisations différentes, avec cycle de vie et Artifacts | faible, contractuel | API B2B | frontière d'organisation (voir [A2A](../protocoles/a2a.md)) |

Trois règles valent pour tous :

1. **Le message entre agents se suffit à lui-même.** L'agent appelé ne voit que ce qu'on lui envoie : objectif, contraintes, identifiants, format de retour attendu.
2. **Le retour est structuré.** Un résultat en texte libre se reparse et se déforme à chaque hop ; un objet typé se valide (voir [Structured outputs](./structured-outputs.md)).
3. **Un message d'un autre agent est une donnée, pas un ordre de l'utilisateur.** La provenance est marquée, et aucune action sensible ne se déclenche sur la seule foi d'un message (voir [Sessions et subagents](./sessions-et-subagents.md)).

### Router : un classifier, pas un agent

Le router est le pattern le plus rentable : il réduit le contexte et les outils de chaque branche sans ajouter de boucle. Il gagne à être traité comme un **classifier** : structured output, temperature 0, des faits en sortie, la route choisie par le code.

```json
{
  "intent": "servicing",
  "bookingRefMentioned": "ABC123",
  "mentionsDisruption": false,
  "outOfScope": false,
  "ambiguous": false
}
```

Le code mappe `intent` vers un agent, envoie `outOfScope` ou `ambiguous` vers une question de clarification ou un humain, et trace la décision. C'est le principe de [Le LLM propose, le code décide](./llm-propose-code-decide.md) appliqué au routage.

## Application : assistant de voyage multi-agent

L'[assistant de voyage](../cas-usage-voyage/index.md) couvre trois domaines aux règles différentes : la recherche (lecture massive, look-to-book), le servicing (dossier existant, fare rules), la gestion des perturbations (urgence, volume soudain, déclenchée par un événement). L'architecture retenue est un **router**, trois **agents spécialisés en lecture** et un **workflow** pour toutes les écritures.

[![Diagramme de containers de l'assistant de voyage multi-agent. Éléments : le voyageur et un conseiller ; dans l'assistant, le router (classifier, structured output), trois agents spécialisés en lecture et proposition (Search agent avec search_offers et reprice_offer, Servicing agent avec get_booking, quote_change et quote_refund, Disruption agent en orchestrator-workers avec get_flight_status), et le workflow d'écriture, du code sans modèle ; en externe, les événements de vol sur Kafka. Relations : le voyageur envoie un message au router ; le router route vers l'un des trois agents selon l'intention, ou escalade vers le conseiller ; le Disruption agent consomme l'événement vol annulé (Kafka) ; chaque agent envoie une proposition typée au workflow, qui valide, reprice, demande la confirmation explicite du voyageur hors du modèle et exécute la booking saga](/img/schemas/voyage-multi-agent.drawio.svg)](pathname:///img/schemas/voyage-multi-agent.drawio.svg)

*Diagramme de containers C4 : les agents lisent et proposent ; le workflow écrit. Aucun agent n'a d'outil d'écriture.*

### Les rôles

| Composant | Nature | Outils | Sortie |
|---|---|---|---|
| Router | classifier (un appel) | aucun | intention et faits, la route est choisie par le code |
| Search agent | agent, boucle courte | `search_offers`, `reprice_offer` (lecture) | `booking_proposal` : `offerId`, prix, expiration |
| Servicing agent | agent | `get_booking`, `quote_change`, `quote_refund` (lecture, sur le dossier du voyageur) | `change_proposal` ou `refund_proposal` |
| Disruption agent | orchestrator-workers | `get_flight_status`, plus des workers lancés en parallèle (même compagnie, partenaires, train) | `reaccommodation_proposal` classée selon la politique |
| Workflow d'écriture | code (graphe ou saga) | `create_booking`, `change_booking`, `cancel_booking` | réservation, changement ou remboursement exécuté |

Une proposition du Servicing agent :

```json
{
  "type": "change_proposal",
  "bookingRef": "ABC123",
  "quoteId": "q-991",
  "newOfferId": "off-77",
  "priceDifference": { "amount": 42.0, "currency": "EUR" },
  "quoteExpiresAt": "2026-12-08T10:42:00Z",
  "explanation": "Vol du vendredi 18 h 05 au lieu de 7 h 30, même fare family."
}
```

### La séquence d'une écriture

1. Le router classe le message en `servicing`.
2. Le Servicing agent lit le dossier, demande un devis, et produit `change_proposal`.
3. Le workflow **valide** : schéma, droits du voyageur sur `bookingRef`, existence de `quoteId`.
4. Il **reprice** : un devis expiré est redemandé, l'écart est montré au voyageur.
5. Il demande la **confirmation explicite** du voyageur, hors du modèle (voir [Sécurité et délégation](../cas-usage-voyage/securite.md)).
6. Il exécute la **saga** avec une idempotency key dérivée de `quoteId`, et compense en cas d'échec partiel (voir [Booking saga](../cas-usage-voyage/booking-saga.md)).

### Décisions et pourquoi

| Décision | Pourquoi | Compromis accepté |
|---|---|---|
| Router plutôt que supervisor | la plupart des messages relèvent d'un seul domaine ; un supervisor ajouterait une boucle de modèle à chaque tour | une question à cheval sur deux domaines demande un second routage |
| Re-router à chaque message plutôt que handoff permanent | le voyageur change de sujet ; le router reprend la main sans qu'un agent ait à savoir « rendre » la conversation | un appel de classifier par message |
| Agents sans outil d'écriture | un agent exposé à du contenu non fiable (avis, emails, documents) ne peut rien engager ; l'écriture a un seul chemin, testable | une étape de plus avant l'action |
| Disruption en orchestrator-workers | le nombre de pistes dépend du cas (vol direct, correspondance, train) ; les workers sont indépendants et parallélisables | coût en tokens plus élevé, borné par un nombre maximal de workers |
| Disruption déclenchée par un événement | une annulation de vol touche des centaines de dossiers à la fois ; un consumer Kafka les traite en file, avec rate limiting | la proposition arrive au voyageur de façon asynchrone |
| État de conversation partagé et typé | les agents ne se parlent pas directement ; chacun lit l'état (voyageur, dossier courant, propositions en attente) | un schéma d'état à faire évoluer avec soin |

Un partenaire (une compagnie, un loueur de voitures) peut exposer son propre agent par A2A. Il devient alors un worker de plus pour le Disruption agent, opaque et contractuel ; sa réponse reste une proposition que le workflow valide.

## Compromis et alternatives

| Option | Contrôle du chemin | Coût et latence | Débogage | Quand la choisir |
|---|---|---|---|---|
| Un seul agent bien outillé | modèle | faibles | une trace | par défaut, tant que les evals tiennent |
| Workflow (chaining, routing, parallelization) | code | faibles, prévisibles | simple | étapes connues, volume élevé |
| Router + agents spécialisés | code au routage, modèle dans chaque branche | modérés | une trace par branche | domaines distincts, peu de questions transverses |
| Supervisor | modèle central | élevés : une boucle de plus à chaque délégation | moyen | tâches qui mêlent souvent plusieurs domaines |
| Orchestrator-workers | modèle | élevés, mais parallélisables | difficile | recherche large, sous-tâches indépendantes et imprévisibles |
| Handoffs, swarm | agent actif | variables | difficile : pas de point central | conversations de service client où chaque spécialiste parle directement à l'utilisateur |
| Evaluator-optimizer | code (bornes) et modèle (critère) | un à n appels de plus | simple si la critique est tracée | critères d'acceptation clairs et vérifiables |

Les frameworks proposent ces patterns clés en main (LangGraph, OpenAI Agents SDK, Claude Agent SDK, Microsoft Agent Framework). Le choix du pattern se fait avant celui du framework : c'est une décision d'architecture, à consigner dans un [ADR](../conception/adr.md).

## Pièges

- **Multi-agent par défaut.** Découper avant d'avoir mesuré un problème multiplie coût et latence. Commencer par un agent ou un workflow (voir [Agent ou workflow](./agent-ou-workflow.md)).
- **Agents qui écrivent en parallèle.** Deux agents modifient le même dossier sur la base de contextes différents. Les écritures passent par un seul workflow.
- **Message entre agents sans contexte.** « Fais le remboursement » sans `bookingRef` ni contrainte : l'agent appelé devine. Le message se suffit à lui-même.
- **Retour en texte libre.** Le résultat est reparsé, déformé, et les erreurs se composent. Un schéma par retour.
- **Boucles de délégation.** Deux agents se renvoient la main indéfiniment. Borner le nombre de hops et de tours par requête, et escalader au-delà.
- **Traces séparées.** Sans identifiant de corrélation propagé à chaque agent, impossible de reconstruire une décision. Une trace par requête, des spans par agent.
- **Permissions héritées.** Un subagent reçoit les droits de l'agent parent « par simplicité ». Chaque agent a ses outils et ses scopes, au plus juste.
- **Évaluer seulement chaque agent.** Chaque agent passe ses evals, le système échoue aux frontières. Ajouter des evals de bout en bout (voir [Evals par personas simulés](../fiabilite-evals/evals-personas-simules.md)).

## Questions d'architecte

1. **Pourquoi pas un seul agent avec tous les outils ?** C'est le bon départ ; on découpe quand les evals montrent une sélection d'outils dégradée, un contexte pollué ou des permissions trop larges.
2. **Router ou supervisor ?** Router si chaque message relève d'un domaine et que le code peut décider ; supervisor si les tâches mêlent souvent plusieurs domaines et que l'enchaînement varie, au prix d'une boucle de plus.
3. **Agent comme outil ou handoff ?** Qui doit garder la conversation : l'agent appelant (outil) ou le spécialiste (handoff) ; le handoff complique l'audit et le retour en arrière.
4. **Comment empêcher qu'une prompt injection dans un email client déclenche un changement de billet ?** L'agent qui lit le contenu non fiable n'a pas d'outil d'écriture ; l'écriture passe par un workflow avec validation et confirmation hors du modèle.
5. **Comment déboguer une mauvaise réponse dans un système à cinq agents ?** Trace unique avec identifiant de corrélation, entrées et sorties structurées de chaque agent, versions des prompts dans chaque span, evals par agent et de bout en bout.

## Voir aussi

- [Agent ou workflow](./agent-ou-workflow.md) : où vit le plan, et commencer simple
- [Sessions et subagents](./sessions-et-subagents.md) : subagents, provenance et canal entre agents
- [Context engineering et RAG](./rag-context-engineering.md) : séparer les contextes, ce que chaque agent voit
- [State graphs](./state-graphs-langgraph.md) : l'état partagé et les subgraphs
- [Le LLM propose, le code décide](./llm-propose-code-decide.md)
- [A2A](../protocoles/a2a.md) : déléguer à l'agent d'une autre organisation
- [Booking saga](../cas-usage-voyage/booking-saga.md) : le workflow d'écriture
- [Guardrails et escalade](../securite-identite/guardrails-et-escalade.md)

## Sources

- Anthropic, *Building effective agents* (déc. 2024) : <https://www.anthropic.com/research/building-effective-agents>
- Anthropic, *How we built our multi-agent research system* (2025) : <https://www.anthropic.com/engineering/multi-agent-research-system>
- Cognition, *Don't Build Multi-Agents* (2025) : <https://cognition.ai/blog/dont-build-multi-agents>
- OpenAI Agents SDK, *Handoffs* : <https://openai.github.io/openai-agents-python/handoffs/>
- OpenAI Swarm (dépôt, expérimental) : <https://github.com/openai/swarm>
- LangGraph, concepts multi-agent (supervisor, hiérarchique, swarm) : <https://langchain-ai.github.io/langgraph/concepts/multi_agent/>
- Microsoft Azure Architecture Center, *AI agent orchestration patterns* : <https://learn.microsoft.com/en-us/azure/architecture/ai-ml/guide/ai-agent-design-patterns>
- Spécification A2A : <https://a2a-protocol.org>
