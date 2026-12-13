---
title: "Observabilité des agents : traces, coût, latence"
sidebar_label: Observabilité des agents
sidebar_position: 5
description: "Tracer un agent de bout en bout avec OpenTelemetry, mesurer latence, tokens, coût et succès métier, masquer les PII, et poser des SLO adaptés."
---

# Observabilité des agents : traces, coût, latence

L'observabilité d'un agent est la capacité à expliquer, après coup et sans le rejouer, pourquoi un tour a pris ce temps, coûté ce prix et produit ce résultat, à partir de ses traces, de ses métriques et de ses logs.

:::tip En bref
- Un agent ne se surveille pas comme une API : le chemin d'exécution change à chaque requête, le coût varie d'un facteur important d'un tour à l'autre, et une réponse « 200 OK » peut être fausse.
- Une seule trace relie l'appel au modèle, chaque tool call, chaque étape de workflow et chaque appel backend ; OpenTelemetry et ses conventions GenAI en donnent le vocabulaire.
- Les métriques utiles sont à trois niveaux : technique (latence, erreurs par outil), économique (tokens, coût par tâche aboutie), métier (succès de parcours, escalades).
- Les prompts et les réponses sont des données personnelles en puissance : masquage à la source, stockage séparé, rétention courte ; l'audit des écritures, lui, se garde.
- Les SLO portent sur le parcours, pas seulement sur la disponibilité ; les invariants métier ne sont pas des SLO, ils alertent à la première violation.
:::

## Le concept

Les fondations (trace, span, attributs, signaux, propagation du contexte) sont posées dans [OpenTelemetry, de zéro à hero](./opentelemetry.md#niveau-0--les-concepts). Cette page ne traite que de ce qui change avec un agent.

| Terme | Sens |
| --- | --- |
| conventions sémantiques GenAI | les noms d'attributs, de spans et de métriques qu'OpenTelemetry définit pour les appels de modèles, les tool calls et les agents |
| TTFT (*time to first token*) | le délai entre l'envoi de la requête au modèle et la réception du premier token en streaming : c'est la latence que perçoit l'utilisateur |
| coût par tâche | la somme des coûts de tokens et d'appels backend d'une tâche, rapportée aux tâches **abouties** |
| taux d'escalade | la part des conversations transmises à un humain (conseiller, approval refusé, red flag) |
| audit trail | l'enregistrement durable et non modifiable de qui a fait quoi, au nom de qui, avec quelle approval |

L'observabilité ne remplace ni les [evals](./evals-llm-as-judge.md), qui mesurent la qualité avant la release, ni le [deterministic simulation testing](./deterministic-simulation-testing.md), qui rejoue l'orchestration. Elle couvre ce qui se passe réellement en production, et elle alimente les deux : les traces d'incidents deviennent des cas d'eval et des scénarios de simulation.

## Le problème résolu

Un architecte d'intégration sait instrumenter une chaîne Spring et Kafka : une requête, un chemin connu, une latence stable, une erreur visible. Un agent casse ces trois hypothèses.

| Hypothèse classique | Ce qui change avec un agent | Conséquence pour l'observabilité |
| --- | --- | --- |
| Le chemin est fixé par le code | Le modèle choisit les outils, leur ordre et leur nombre | Un dashboard par endpoint ne dit rien ; il faut la trace de chaque tour |
| Même entrée, même sortie | Le modèle ne répond jamais deux fois de la même façon | On ne reproduit pas un incident en relançant la requête ; la trace doit contenir de quoi l'expliquer |
| Le coût d'une requête est à peu près constant | Le nombre de tours, de tokens et de tool calls varie fortement | Le coût se mesure par requête et par tâche, pas en moyenne mensuelle |
| Une erreur est une exception ou un code HTTP | Une réponse fausse, un critère relâché en silence, une boucle de recherches renvoient tous `200` | Il faut des signaux métier (succès de parcours, escalades) en plus des signaux techniques |

Sans trace de bout en bout, une plainte du type « l'assistant a mis vingt secondes puis s'est trompé de vol » ne se diagnostique pas : on ne sait pas si le temps est passé dans le modèle, dans le GDS ou dans trois retries, ni quel résultat d'outil a conduit à l'erreur.

## Comment ça marche

### Une trace de bout en bout

Une requête du voyageur produit une seule trace, de l'assistant jusqu'aux backends. Le mécanisme est celui de toute trace distribuée (voir [la propagation du contexte](./opentelemetry.md#niveau-5--propagation-du-contexte)) ; le saut propre à un agent est celui du harness au MCP server, où `traceparent` voyage en en-tête du transport Streamable HTTP.

[![Trace d'un tour de l'assistant de voyage : le contexte traceparent se propage de l'assistant au MCP server, aux adapters puis aux backends ; la cascade de spans montre invoke_agent pour le tour, trois spans chat pour le modèle, deux spans execute_tool (search_offers, reprice_offer) contenant chacun un span tools/call côté MCP server, puis les spans du cache et des backends GDS/NDC et pricing ; la colonne de droite liste les attributs portés par les spans chat, execute_tool et côté plateforme.](/img/schemas/observabilite-trace.drawio.svg)](pathname:///img/schemas/observabilite-trace.drawio.svg)

*Un tour lent s'explique span par span : ici, le temps se partage entre trois appels au modèle et deux tool calls, dont le shopping GDS/NDC.*

Les spans à créer pour un tour d'agent, en plus des spans aux frontières que pose l'instrumentation automatique (voir [Combien de spans ?](./opentelemetry.md#combien-de-spans-)) :

| Span | Où | Ce qu'il porte |
| --- | --- | --- |
| Tour de l'agent (racine) | harness | identifiant de conversation, tenant, version de l'agent et des prompts, issue du tour |
| Appel au modèle | harness ou model gateway | modèle demandé et servi, tokens d'entrée et de sortie, tokens servis depuis le cache de prompt, TTFT, raison d'arrêt |
| Tool call | harness | nom de l'outil, statut, durée ; arguments seulement s'ils sont sans PII |
| Traitement MCP | MCP server | méthode, outil, scope vérifié, résultat de validation, approval demandée ou non |
| Étape de workflow | orchestrator | étape de la saga, compensation, idempotency key, nombre de retries |
| Appel backend | adapter | backend, cache hit ou miss, timeout, état du circuit breaker |

### OpenTelemetry et les conventions GenAI

OpenTelemetry fournit le SDK, le format OTLP, le Collector et des semantic conventions (voir [les pièces d'OTel](./opentelemetry.md#les-pièces)). Les conventions GenAI couvrent les appels aux modèles, les tool calls et les agents. Les attributs suivants en font partie :

| Attribut | Contenu |
| --- | --- |
| `gen_ai.operation.name` | le type d'opération, par exemple `chat`, `execute_tool`, `invoke_agent` |
| `gen_ai.request.model` | le modèle demandé |
| `gen_ai.response.model` | le modèle qui a réellement répondu |
| `gen_ai.usage.input_tokens` | les tokens d'entrée |
| `gen_ai.usage.output_tokens` | les tokens de sortie |
| `gen_ai.tool.name` | le nom de l'outil appelé |

Les conventions définissent aussi des métriques côté client, dont la durée d'une opération et l'usage de tokens, et précisent que le contenu des messages (prompts, réponses, arguments d'outils) n'est pas capturé par défaut : sa capture est un choix explicite.

:::caution À vérifier
Les conventions GenAI sont encore en statut de développement et changent d'une version à l'autre : l'attribut qui identifie le fournisseur a été renommé, la représentation du contenu des messages a évolué, et des conventions propres à MCP sont en cours de définition. Fixer la version des conventions utilisée, la noter dans l'ADR d'observabilité, et vérifier les noms exacts dans la spécification avant d'écrire des requêtes ou des dashboards qui en dépendent. La propagation du contexte de trace dans les messages MCP eux-mêmes (et non dans l'en-tête HTTP) n'est pas encore normalisée : à vérifier dans la version de la spécification MCP visée.
:::

Pourquoi s'aligner sur ces conventions plutôt que sur des noms maison : les plateformes de tracing LLM et les APM savent les lire, et changer de backend d'observabilité ne demande pas de réécrire l'instrumentation.

### Quand l'assistant est externe

Dans le scénario de référence du [cas voyage](../cas-usage-voyage/index.md), l'assistant est une IA externe. La plateforme ne voit ni ses appels au modèle ni ses tokens : la trace commence au MCP server. Conséquences :

- la latence perçue par le voyageur n'est pas mesurable côté plateforme ; on mesure la latence par outil et on publie un SLO par outil ;
- le coût en tokens est celui de l'assistant ; le coût de la plateforme est celui des appels backend (look-to-book) ;
- le succès métier se mesure sur les écritures : offres repricées, réservations confirmées, annulations.

Quand l'agent est interne (agent dédié de la plateforme), la trace couvre tout. Voir [IA généraliste ou agent dédié](../fondamentaux/generaliste-ou-agent-dedie.md).

### Les métriques

| Niveau | Métrique | Découpage | Pourquoi |
| --- | --- | --- | --- |
| Latence | TTFT | modèle, taille du prompt | ce que l'utilisateur attend avant de voir quelque chose |
| Latence | durée d'un tour, p50 et p95 | nombre de tool calls | un tour à cinq outils n'a pas le même budget qu'un tour sans outil |
| Latence | durée par outil, p95 et p99 | outil, backend | isole le GDS lent du modèle lent |
| Tokens | tokens d'entrée, de sortie, servis depuis le cache | modèle, étape | détecte un historique qui gonfle ou un cache de prompt cassé |
| Coût | coût par conversation | intention, canal | budget et détection des conversations anormales |
| Coût | coût par tâche **aboutie** | type de tâche | le seul coût qui a un sens métier : une conversation bon marché qui échoue coûte cher |
| Erreurs | taux d'erreur par outil | outil, code d'erreur | distingue l'erreur métier attendue (`PRICE_CHANGED`) de la panne |
| Comportement | tool calls par tour, recherches par conversation | outil | détecte les boucles de recherches et l'explosion du look-to-book |
| Humain | taux d'escalade, taux d'approval refusée | motif | une hausse signale un agent qui comprend mal ou propose mal |
| Métier | taux de succès de parcours | type de tâche | la seule mesure qui dit si l'agent sert à quelque chose |

Le coût d'un appel au modèle se calcule à partir des tokens portés par le span et d'une table de prix versionnée par modèle, tenue hors du code. Il s'agrège ensuite par conversation et par tâche grâce aux attributs du span racine.

### Logs et audit

Deux flux, deux régimes :

| Flux | Contenu | Masquage | Rétention |
| --- | --- | --- | --- |
| Télémétrie de diagnostic | spans, métriques, logs techniques | identifiants pseudonymisés, pas de contenu par défaut | courte, alignée sur le besoin de diagnostic |
| Contenu des échanges | prompts, réponses, arguments et résultats d'outils | masquage des PII à la source, accès restreint | courte, échantillonnée, stockage séparé |
| Audit des écritures | qui, au nom de qui, quelle opération, empreinte du payload, approval, résultat | pas de donnée de paiement, références plutôt que valeurs | longue, fixée par les obligations légales et contractuelles |

Règles de masquage pour le voyage :

- **Jamais dans les logs** : numéro de carte de paiement, cryptogramme, documents d'identité en clair. Le paiement passe par le PSP et le log ne voit qu'une référence.
- **Pseudonymisés** : identifiant du voyageur, email, téléphone. Une table de correspondance séparée, à accès restreint, permet de revenir à la personne si nécessaire et d'honorer un effacement.
- **Masqués dans le contenu** : noms des passagers, dates de naissance, numéros de passeport qui apparaissent dans les prompts ou les réponses.

Le masquage se fait au plus près de la source (dans le SDK ou dans un processor du Collector), pas dans le backend d'observabilité : une fois la PII exportée vers un tiers, il est trop tard.

Les durées de rétention sont à fixer avec le DPO et la politique de rétention de l'entreprise. Point de départ à calibrer : quelques semaines pour le contenu échantillonné, la durée légale pour l'audit.

### Échantillonnage

Tracer tout coûte cher, surtout avec le contenu. Le principe du tail sampling et son prix (gateway à état, load balancing par `trace_id`) sont décrits dans [l'échantillonnage](./opentelemetry.md#léchantillonnage). Pour un agent, les critères de conservation changent : toutes les traces en erreur, lentes, **escaladées** ou ayant mené à une **écriture**, et un échantillon des autres. Les métriques, elles, se calculent sur 100 % des requêtes, avant échantillonnage.

### SLO et alertes

Un SLO d'agent porte sur ce que vit l'utilisateur. Les valeurs ci-dessous sont des **points de départ à calibrer** sur les mesures réelles, pas des cibles recommandées.

| SLO | Indicateur (SLI) | Objectif de départ |
| --- | --- | --- |
| Disponibilité des outils de lecture | part des `search_offers` et `reprice_offer` sans erreur technique | 99,5 % sur 28 jours |
| Latence des outils de lecture | part des `search_offers` sous 3 s | 95 % sur 28 jours |
| Réactivité de l'agent (agent interne) | part des tours avec TTFT sous 2 s | 95 % sur 28 jours |
| Succès de parcours | part des intentions de réservation qui aboutissent à une réservation ou à un refus explicite du voyageur | à fixer après un mois de mesure |
| Coût | coût médian par réservation aboutie | budget fixé par le métier |

Les invariants métier ne sont pas des SLO : une double réservation, une confirmation sans paiement validé, une écriture sans approval n'ont pas de budget d'erreur. Chaque occurrence déclenche une alerte immédiate et un incident.

Pour les SLO, alerter sur le *burn rate* (la vitesse de consommation du budget d'erreur) sur deux fenêtres, une courte et une longue, comme le décrit le SRE Workbook de Google : on évite à la fois l'alerte sur un pic isolé et la détection trop tardive d'une dégradation lente.

Alertes propres aux agents, en plus des SLO :

- coût par conversation au-dessus d'un plafond (boucle de tool calls) ;
- nombre de recherches par conversation au-dessus d'un plafond (look-to-book) ;
- hausse du taux d'escalade ou d'approval refusée après un déploiement ;
- changement du modèle servi (`gen_ai.response.model`) sans changement de configuration.

### L'agent, un nouvel utilisateur des données

Un agent qui interroge des données se surveille comme un **nouvel utilisateur des données**, avec une particularité : il peut enchaîner des centaines de requêtes en quelques minutes, sans fatigue et sans intuition qu'il se trompe. Les quotas de tool calls, de tokens et de montants sont décrits dans [Gouvernance, audit et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) ; il faut y ajouter le **volume de données** lu.

| Signal à suivre, par agent et par utilisateur | Quota ou seuil | Effet au dépassement |
| --- | --- | --- |
| Lignes lues ou volume scanné par requête | plafond par requête | requête refusée, l'agent doit affiner |
| Lignes lues par conversation ou par heure | plafond cumulé | **circuit breaker** : l'agent passe en lecture restreinte, une alerte part |
| Nombre de sources ou de tables distinctes touchées | écart à la ligne de base de l'agent | alerte, revue de l'usage |
| Accès refusés par les droits de données | hausse brutale | alerte sécurité : tentative d'exfiltration possible (voir [Prompt injection](../securite-identite/prompt-injection.md)) |
| Données sensibles lues (PII, données de santé, R&D) | toute lecture hors des usages prévus | trace d'audit, revue |

Le circuit breaker vit dans le code, entre l'agent et la source (harness, MCP server ou passerelle de données), jamais dans le prompt : un agent qui boucle ne s'arrête pas parce qu'on lui a demandé d'être raisonnable. Ses seuils se calibrent sur la ligne de base observée pendant le pilote, et son déclenchement est lui-même un événement tracé.

## Les outils

Les outils se rangent en catégories qui se combinent. Les exemples cités sont connus, sans recommandation.

| Catégorie | Rôle | Exemples |
| --- | --- | --- |
| Standard et collecte | instrumentation, format, routage, masquage, échantillonnage | OpenTelemetry (SDK, Collector) ; bibliothèques d'instrumentation LLM comme OpenLLMetry ou OpenInference |
| Plateformes de tracing LLM | visualiser les tours, le contenu, les tokens, relier traces et evals | Langfuse, LangSmith, Arize Phoenix |
| APM et backends de traces | traces distribuées de toute la plateforme, corrélation avec l'infrastructure | Jaeger, Grafana Tempo, Datadog, Honeycomb |
| Métriques et dashboards | séries temporelles, SLO, alertes | Prometheus, Grafana |

Critères de choix : capacité à ingérer OTLP (pour ne pas lier l'instrumentation à un fournisseur), hébergement possible chez soi quand le contenu des échanges contient des données personnelles, lien entre une trace et un cas d'eval, coût au volume de spans.

## Application : assistant de voyage

### Le dashboard type

Un dashboard par audience, mais une même source : les spans et les métriques OpenTelemetry.

| Panneau | Contenu | Audience |
| --- | --- | --- |
| Santé des outils | taux d'erreur et latence p95 par outil (`search_offers`, `reprice_offer`, `create_booking`, `cancel_booking`), état des circuit breakers par backend | exploitation |
| Parcours | entonnoir search → repricing → approval → booking → ticketing ; part de `PRICE_CHANGED` au repricing ; abandons par étape | produit |
| Coût | coût par conversation et par réservation aboutie, tokens par tour, recherches par réservation (look-to-book), part de tokens servis depuis le cache | finance, architecture |
| Qualité | score du juge en ligne, taux d'escalade vers un conseiller, approvals refusées, offres citées absentes des résultats d'outils (doit être nul) | produit, qualité |
| Invariants | doubles réservations, confirmations sans paiement, écritures sans approval : compteurs qui doivent rester à zéro | tous |
| Versions | modèle servi, versions de prompts et d'outils, annotations de déploiement sur chaque courbe | tous |

Le panneau Versions est souvent oublié. Sans lui, une dégradation après un changement de prompt ressemble à du bruit.

### Une investigation type

1. Une alerte signale une hausse du coût par réservation aboutie.
2. Le panneau Parcours montre plus de `PRICE_CHANGED` au repricing, et le panneau Coût plus de recherches par réservation.
3. Les traces échantillonnées montrent que l'agent relance `search_offers` après chaque `PRICE_CHANGED` au lieu de présenter le nouveau prix.
4. L'annotation de déploiement pointe une nouvelle version du prompt système.
5. Les traces fautives deviennent des cas du golden dataset (voir [Evals : jeux de test et LLM-as-judge](./evals-llm-as-judge.md)), et la régression est bloquée en CI la fois suivante.

## Compromis et alternatives

| Choix | Pour | Contre | Quand le choisir |
| --- | --- | --- | --- |
| Capturer le contenu des échanges | diagnostic complet, cas d'eval réalistes | PII, volume, coût, surface d'attaque | échantillonné, masqué, rétention courte, accès restreint |
| Ne capturer que les métadonnées | sobre, peu de risque | on ne comprend pas pourquoi le modèle a choisi | par défaut, en complément d'un échantillon de contenu |
| Plateforme LLM dédiée | vue par conversation, lien avec les evals | un outil de plus, corrélation avec l'infrastructure à faire | équipe produit qui itère sur les prompts |
| APM généraliste seul | une seule vue pour toute la plateforme | vue conversationnelle limitée | plateforme où l'agent est un composant parmi d'autres |

Le choix entre head et tail sampling est générique : voir [l'échantillonnage](./opentelemetry.md#léchantillonnage).

## Pièges

- **Mesurer le coût moyen par requête.** Il masque les conversations qui bouclent. Mesurer la distribution et le coût par tâche aboutie.
- **Logger les prompts complets par défaut.** On exporte des PII vers un tiers sans l'avoir décidé. Le contenu est opt-in, masqué et échantillonné.
- **Casser la trace au MCP server.** Un MCP server qui ne lit pas `traceparent` ou un adapter qui ne le propage pas coupe la chaîne en deux traces impossibles à relier (voir [la propagation du contexte](./opentelemetry.md#niveau-5--propagation-du-contexte)).
- **Traiter `PRICE_CHANGED` comme une erreur technique.** Il gonfle le taux d'erreur et déclenche des alertes inutiles. Séparer erreurs métier attendues et pannes.
- **Oublier le modèle servi.** Un fournisseur ou un model gateway peut router vers une autre version ; sans `gen_ai.response.model`, la dérive est invisible.
- **Des SLO uniquement techniques.** Un agent disponible à 99,9 % qui ne réserve rien respecte ses SLO. Ajouter le succès de parcours.

## Questions d'architecte

1. **Pourquoi une trace de bout en bout plutôt que des logs par service ?** Le chemin change à chaque tour ; seule la trace relie le choix du modèle, le tool call et l'appel backend qui l'a servi.
2. **Que voit la plateforme quand l'assistant est externe ?** Seulement les tool calls reçus par le MCP server : SLO par outil, coût backend, succès mesuré sur les écritures.
3. **Comment calculer le coût par tâche ?** Tokens des spans de modèle multipliés par une table de prix versionnée, plus le coût des appels backend, agrégés par conversation et rapportés aux tâches abouties.
4. **Que met-on dans les logs, que masque-t-on ?** Métadonnées et identifiants pseudonymisés par défaut ; contenu échantillonné et masqué à la source ; jamais de donnée de paiement ; audit des écritures conservé longtemps.
5. **Pourquoi une double réservation n'a-t-elle pas de SLO ?** C'est un invariant : aucun budget d'erreur, alerte et incident à la première occurrence.

## Voir aussi

- [OpenTelemetry, de zéro à hero](./opentelemetry.md) : les fondations que cette page suppose acquises, par niveaux sur un lab (signaux, grain des spans, propagation, Collector, sampling, voies d'instrumentation).
- [Evals : jeux de test et LLM-as-judge](./evals-llm-as-judge.md) : les traces de production nourrissent le golden dataset.
- [Deterministic simulation testing](./deterministic-simulation-testing.md) : rejouer ce que la trace a révélé.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md) : où la trace traverse le MCP server et les adapters.
- [Exigences non fonctionnelles du voyage](../cas-usage-voyage/exigences.md) : SLO, look-to-book, traçabilité.
- [Booking saga](../cas-usage-voyage/booking-saga.md) : les étapes de workflow à tracer.
- [Sécurité et délégation](../cas-usage-voyage/securite.md) : données personnelles et identité propagée.
- [Prompt registry](../fondamentaux/prompt-registry.md) : les versions de prompts à porter dans les spans.

## Sources

- OpenTelemetry, conventions sémantiques pour l'IA générative : <https://opentelemetry.io/docs/specs/semconv/gen-ai/>
- Google, *The Site Reliability Workbook*, chapitre « Alerting on SLOs » : <https://sre.google/workbook/alerting-on-slos/>
- OWASP, Logging Cheat Sheet : <https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html>
- Spécification MCP : <https://modelcontextprotocol.io>
