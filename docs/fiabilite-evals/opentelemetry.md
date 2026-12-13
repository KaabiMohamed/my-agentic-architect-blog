---
title: "OpenTelemetry, de zéro à hero"
sidebar_label: OpenTelemetry
sidebar_position: 4
description: "OpenTelemetry par niveaux, sur un lab qui tourne : trois services de réservation, Kafka et Grafana LGTM. Traces, bon grain des spans, spans métier, métriques, logs corrélés, propagation, recherche de traces, Collector, sampling et décisions d'architecture."
---

# OpenTelemetry, de zéro à hero

OpenTelemetry (OTel) est le standard ouvert, porté par la CNCF, qui définit comment une application produit, enrichit et transporte sa télémétrie (traces, métriques, logs) jusqu'à l'outil d'analyse de son choix.

Cet article part de zéro et monte par niveaux. Il s'appuie sur un exemple qui tourne vraiment : trois services de réservation, un broker Kafka et la pile Grafana LGTM. Toutes les captures viennent de ce lab, dont le code est dans le dépôt : [labs/otel-lgtm](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/labs/otel-lgtm).

:::tip En bref
- OTel **produit et transporte** la télémétrie ; il ne la stocke pas et ne l'affiche pas. Le backend (Tempo, Jaeger, Prometheus, Loki, Elastic, un APM du marché) reste un choix séparé.
- Les pièces : une **API** neutre dans le code, un **SDK** qui échantillonne et exporte, de l'**instrumentation** automatique ou manuelle, le protocole **OTLP**, et le **Collector** qui reçoit, transforme et route.
- L'agent Java donne, sans une ligne de code, une trace complète **HTTP → HTTP → Kafka** à travers trois services. Le métier (repricing, prix modifié, issue de la réservation) s'ajoute dans le code, en trois éléments.
- Le **bon grain** décide de la valeur d'une trace : un span par entrée, par appel qui sort et par étape métier qui peut être lente ou échouer seule ; le reste en **attributs** et en **événements**. Trop de spans rend la trace illisible et chère ; trop peu cache où part le temps.
- La valeur vient de la **corrélation** : un même `trace_id` relie les spans de tous les services, les logs émis pendant la requête et les métriques.
- Les décisions d'architecte sont dans le Collector : topologie agent et gateway, **tail sampling**, masquage des PII, routage par tenant, maîtrise du coût.
:::

## Le parcours

| Niveau | Ce qu'on apprend | Ce qu'on voit dans Grafana |
| --- | --- | --- |
| [0. Les concepts](#niveau-0--les-concepts) | signaux, spans, pièces d'OTel | |
| [1. Première trace](#niveau-1--première-trace-sans-code) | le lab, instrumentation sans code, `service.name` | une trace sur trois services |
| [2. Spans métier](#niveau-2--spans-métier-erreurs-et-événements) | span métier, statut d'erreur, événement, le bon grain | une panne et un prix modifié |
| [3. Métriques](#niveau-3--métriques-métier) | compteur métier, cardinalité | les issues de réservation par seconde |
| [4. Logs corrélés](#niveau-4--logs-corrélés) | `trace_id` dans les logs | du log à la trace, en un clic |
| [5. Propagation](#niveau-5--propagation-du-contexte) | `traceparent`, headers Kafka, span link | la trace qui traverse Kafka |
| [6. Interroger](#niveau-6--interroger--traceql-service-map-red) | recherche de traces, service graph, RED | traces lentes, carte des services |
| [7. Production](#niveau-7--en-production--collector-et-échantillonnage) | Collector, coût, tail sampling, voies d'instrumentation | |
| [8. Architecture](#niveau-8--application--la-plateforme-de-voyage) | décisions sur la plateforme de voyage | |

## Niveau 0 : les concepts

### Le problème résolu

Avant OTel, chaque APM avait son agent, son format et ses en-têtes de propagation. Trois conséquences :

1. **Verrouillage** : changer d'outil supposait de réinstrumenter tout le parc.
2. **Traces coupées** : deux services instrumentés par deux outils différents ne se comprenaient pas, et la trace s'arrêtait à la frontière.
3. **Corrélation manuelle** : chaque équipe inventait son identifiant de corrélation dans les logs, rarement propagé jusqu'au bout.

OTel règle les trois par la standardisation : une API commune, un protocole commun (OTLP), un format de propagation commun (W3C Trace Context), des noms d'attributs communs (semantic conventions). Le choix du backend devient une décision de configuration, réversible.

### Les signaux

| Signal | Question à laquelle il répond | Exemple dans le lab |
| --- | --- | --- |
| Traces | Où le temps est-il passé pour **cette** requête, et où a-t-elle échoué ? | une réservation qui traverse booking, pricing, Kafka et notification |
| Métriques | Comment se porte le système **en agrégé** ? | réservations par seconde et par issue, latence p90 par route |
| Logs | Que s'est-il passé exactement, avec quel détail ? | « Réservation confirmée, PNR 1CCE90 » |

Une **trace** est un arbre de **spans**. Un span représente une opération chronométrée : un nom, un début, une durée, un statut, un span parent, des attributs, et éventuellement des événements (une exception, un prix modifié) et des **links** vers d'autres spans.

| Terme | Sens |
| --- | --- |
| `trace_id` | identifiant de 16 octets commun à tous les spans d'une même requête |
| `span_id` | identifiant de 8 octets d'un span ; le span suivant le reçoit comme parent |
| span kind | rôle du span : `SERVER`, `CLIENT`, `PRODUCER`, `CONSUMER`, `INTERNAL` |
| resource | ce qui émet la télémétrie : `service.name`, `service.version`, environnement, hôte, pod |
| attribut | paire clé-valeur portée par un span, une métrique ou un log |
| span link | lien vers un span d'une autre trace, utilisé quand une opération a plusieurs causes (un batch de messages) |
| exemplar | référence, portée par un point de métrique, vers une trace représentative |
| semantic conventions | les noms standard des attributs et des spans (`http.request.method`, `db.system`, `messaging.system`, `gen_ai.request.model`…) ; les conventions GenAI sont détaillées dans [Observabilité des agents](./observabilite-agents.md#opentelemetry-et-les-conventions-genai) |

### Span, attribut ou événement

Trois outils décrivent une opération ; bien choisir entre eux fait la différence entre une trace lisible et une trace bruyante.

| Outil | Ce qu'il porte | À utiliser pour |
| --- | --- | --- |
| Span | une durée, un statut, un parent | une opération dont on veut voir **le temps** ou **l'échec** à part : une entrée dans le service, un appel qui en sort, une étape métier |
| Attribut | une valeur sur un span | le **contexte** : identifiant métier, issue, code d'erreur, tenant |
| Événement | un instant nommé dans un span, avec ses attributs | un **jalon** ou un résultat au milieu d'une opération : prix modifié, cache hit, retry |

Le réflexe à prendre : avant d'ouvrir un span, se demander si un attribut ou un événement sur le span courant ne suffit pas. Le niveau 2 en tire une règle.

### Les pièces

| Pièce | Rôle | Point d'architecture |
| --- | --- | --- |
| API | interface appelée par le code pour créer spans et métriques | sans SDK installé, elle ne fait rien : une bibliothèque peut s'instrumenter sans imposer de choix |
| SDK | implémentation : sampler, processors, batching, exporters | configuré hors du code, par des réglages standard communs à tous les langages |
| Instrumentation automatique | agent ou bibliothèques qui instrumentent les frameworks sans toucher au code | couvre HTTP, JDBC, clients Kafka, gRPC, logs ; ne voit rien du métier |
| Instrumentation manuelle | spans, attributs et métriques écrits dans le code | là où se trouve la valeur métier : étape de saga, décision, règle tarifaire |
| OTLP | protocole de transport standard, en gRPC (port 4317) ou HTTP/protobuf (port 4318) | un seul format pour les trois signaux, compris par la plupart des backends |
| Collector | processus qui reçoit, transforme et exporte la télémétrie | un pipeline par signal : réception, traitements, export |

## Niveau 1 : première trace, sans code

### Le lab

[![Diagramme de containers du lab OpenTelemetry. Système « Services du lab » : booking-service, pricing-service et notification-service (Java avec l'agent OpenTelemetry) et le topic Kafka booking.confirmed. Système « Image grafana/otel-lgtm, un seul conteneur » : le Collector OpenTelemetry, les stockages Tempo (traces), Loki (logs) et Prometheus (métriques), et Grafana. Relations : booking-service appelle pricing-service en HTTP avec l'en-tête traceparent ; booking-service publie la réservation sur booking.confirmed, contexte en header ; notification-service consomme booking.confirmed ; les trois services envoient leur télémétrie au Collector en OTLP ; le Collector écrit les traces dans Tempo, les logs dans Loki et les métriques dans Prometheus ; Grafana lit les trois.](/img/schemas/otel-lab-vue.drawio.svg)](pathname:///img/schemas/otel-lab-vue.drawio.svg)

*Diagramme de containers C4 : trois services, deux frontières (HTTP et Kafka), un seul conteneur pour collecter, stocker et afficher.*

| Service | Rôle | Comportement simulé |
| --- | --- | --- |
| `booking-service` | reçoit `POST /bookings`, reprice l'offre, publie la réservation sur le topic `booking.confirmed` | renvoie 200, 409 si le prix a changé, 500 si le pricing est en panne |
| `pricing-service` | `GET /prices/{offerId}` | 5 % de réponses lentes (2,5 s), 5 % de pannes (503), 10 % de prix modifiés |
| `notification-service` | consomme `booking.confirmed` | 30 ms de traitement par message |

Le backend est l'image **`grafana/otel-lgtm`** : un Collector OTel, Tempo pour les traces, Loki pour les logs, Prometheus pour les métriques, Pyroscope pour les profils, et Grafana pour tout afficher, dans un seul conteneur. Elle est faite pour le développement et la démonstration ; en production, chaque brique s'opère séparément.

Le code et les instructions de lancement sont dans [labs/otel-lgtm](https://github.com/KaabiMohamed/my-agentic-architect-blog/tree/main/labs/otel-lgtm).

### Instrumentation sans code

Chaque service démarre avec l'agent OpenTelemetry. Pour HTTP, Kafka et les logs, le code ne contient rien d'OTel : la configuration est **hors du code**, dans des réglages standard communs à tous les langages. Trois réglages suffisent :

- le **nom du service** ;
- la **destination** de la télémétrie : ici le Collector de l'image LGTM, en OTLP ;
- les **attributs communs** à toute la télémétrie du service : domaine (`voyage`), environnement (`lab`).

`service.name` est la clé de toutes les vues : recherche de traces, carte des services, filtre des logs, dashboards, alertes. Le changer casse l'historique et les règles qui s'y réfèrent. C'est donc une **décision de nommage gouvernée** (une convention par domaine, un nom stable, choisi une fois), pas un détail de déploiement laissé à chaque équipe.

### La trace

Dans Grafana, une réservation confirmée :

[![Trace d'une réservation confirmée dans Grafana Tempo : POST /bookings sur booking-service (93 ms), qui contient le span booking.reprice, le GET client et le span serveur GET /prices/{offerId} de pricing-service (89 ms), puis booking.confirmed publish (2,6 ms) et, dans notification-service, booking.confirmed process (30 ms). Trois services, six spans, 125 ms au total.](/img/otel-lab/trace-confirmee.png)](pathname:///img/otel-lab/trace-confirmee.png)

*Une réservation confirmée : 3 services, 6 spans, 125 ms. Seul `booking.reprice` vient du code ; le reste est produit par l'agent.*

À lire de haut en bas :

1. `POST /bookings` : span `SERVER`, posé automatiquement à l'entrée du service.
2. `booking.reprice` : span métier, ajouté dans le code (niveau 2).
3. `GET` : span `CLIENT` de l'appel sortant ; l'agent injecte l'en-tête `traceparent` dans la requête.
4. `GET /prices/{offerId}` dans **pricing-service** : un autre processus, la même trace. Le nom utilise la route, pas l'URL réelle, pour garder une cardinalité bornée.
5. `booking.confirmed publish` : span `PRODUCER` de Kafka ; le contexte part dans les headers du record.
6. `booking.confirmed process` dans **notification-service** : span `CONSUMER`, enfant du producer. La trace continue de l'autre côté du broker.

Le dernier span déborde après la fin de la réponse HTTP : la notification est asynchrone, et la trace le montre.

Six spans pour trois services, c'est le bon grain : cinq spans aux **frontières** (entrée HTTP, appel HTTP, entrée HTTP du pricing, publication, consommation), posés par l'agent, et **un** span métier. Chaque span répond à une question (où part le temps, où est l'échec) ; aucun n'est là pour décorer.

## Niveau 2 : spans métier, erreurs et événements

### Ce que le code ajoute

L'agent ne sait rien du métier. Le code du lab ajoute trois éléments, et seulement trois :

| Élément | Type | Pourquoi | Où on le voit |
| --- | --- | --- | --- |
| `booking.reprice` | span, avec l'identifiant de l'offre en attribut ; statut `error` et exception enregistrée si le pricing ne répond pas | le repricing est une étape métier qui peut être lente ou échouer seule ; l'agent ne la connaît pas | capture « panne du pricing » ci-dessous |
| `price_changed` | événement sur le span courant, avec le prix attendu et le prix actuel | un prix modifié est un résultat métier attendu, pas une panne | capture « prix modifié » ci-dessous |
| `bookings` | compteur, avec l'issue de la réservation en attribut : `confirmed`, `price_changed` ou `error` | suivre les issues en agrégé, sur trois valeurs seulement | capture du [niveau 3](#niveau-3--métriques-métier) |

Un point décide de la forme de l'arbre : pendant le repricing, **le span métier devient le contexte courant**. Les spans automatiques créés pendant ce temps, ici l'appel `GET` vers le pricing, s'y rattachent comme enfants.

### Une panne : statut d'erreur

Quand le pricing renvoie 503, la trace le dit sans ouvrir un seul log :

[![Trace en erreur dans Grafana Tempo : POST /bookings en 500, le span booking.reprice en erreur avec le message de statut « pricing indisponible » et l'exception enregistrée, message 503 Service Unavailable. Grafana désigne pricing-service GET /prices/{offerId} comme span en cause, 96 % de la durée de la trace.](/img/otel-lab/trace-erreur.png)](pathname:///img/otel-lab/trace-erreur.png)

*La panne du pricing : statut `error`, message métier, exception enregistrée, et le span en cause désigné par Grafana.*

### Un résultat métier : événement, pas erreur

Un prix modifié n'est **pas** une erreur technique : c'est un résultat métier attendu. Il se trace en **événement** sur le span courant, avec les deux prix, et le service répond 409 avec le statut `PRICE_CHANGED`.

[![Détail du span POST /bookings d'une réservation à prix modifié : attributs HTTP standard (http.request.method POST, http.response.status_code 409, http.route /bookings, url.path, server.port 8081), attributs de resource (service.name booking-service, service.namespace voyage, deployment.environment.name lab, version de l'agent 2.34.0 et du SDK 1.68.0), statut unset, et un événement price_changed avec price.current 452 et price.expected 420.](/img/otel-lab/trace-prix-change.png)](pathname:///img/otel-lab/trace-prix-change.png)

*La réponse 409 : statut `unset`, pas `error`, et l'événement `price_changed` avec les deux prix.*

Deux choses à remarquer sur cette capture :

- Les attributs à gauche (`http.request.method`, `http.response.status_code`, `http.route`, `server.port`) sont les **semantic conventions** : les mêmes noms dans tous les langages et tous les backends.
- Le statut reste `unset` malgré le 409 : selon les conventions HTTP, un 4xx n'est pas une erreur du **serveur**. Le tail sampling sur les erreurs et les alertes ne seront donc pas noyés par les prix modifiés.

### Combien de spans ?

Le repricing a mérité un span ; le prix modifié, non. La même question se pose à chaque ligne de code : un span se stocke, s'affiche et se lit. Trop peu, on ne voit pas où part le temps ; trop, l'arbre devient illisible et coûte cher : une trace de quatre cents spans ne se lit pas mieux qu'une trace vide. Il n'existe pas de nombre officiel, mais les pratiques convergent :

| Où | Un span ? | Pourquoi | Dans le lab |
| --- | --- | --- | --- |
| Entrée du service (requête HTTP, message consommé) | oui, `SERVER` ou `CONSUMER`, automatique | la racine du travail du service | `POST /bookings`, `booking.confirmed process` |
| Chaque appel qui sort : HTTP, base, broker | oui, `CLIENT` ou `PRODUCER`, automatique, **un par tentative** | là où part le temps, d'où viennent les pannes | `GET` vers le pricing, `booking.confirmed publish` |
| Étape métier qui peut être lente, échouer seule ou se répéter | oui, span manuel | le diagnostic en dépend | `booking.reprice` |
| Mapping, validation, calcul en mémoire | non : attribut du span courant, ou rien | quelques microsecondes ; une erreur se voit sur le span parent | la construction de la réponse |
| Jalon ou résultat dans une opération | non : événement ou attribut | l'information sans le bruit | `price_changed` |
| Élément d'une boucle ou d'un lot | non : un span par lot, ou par paquet de 10 à 100 | 10 000 spans par requête, c'est du bruit | |

La règle tient en une phrase : **un span là où le temps peut partir ou l'erreur venir d'ailleurs** (réseau, base, autre système), et un span manuel pour une étape métier qu'on veut voir seule. Trois compléments :

- **Le contexte va en attributs** du span courant : identifiant métier, issue, code d'erreur. Honeycomb recommande des spans riches en attributs plutôt qu'une forêt de sous-spans ; c'est aussi ce qui rend les requêtes du niveau 6 possibles.
- **Le nom du span reste générique** : `booking.reprice`, pas `booking.reprice 4711`. L'identifiant va dans un attribut, sinon chaque requête crée un nom de span distinct.
- **Un repère** : au-delà d'une vingtaine de spans pour une requête simple, l'instrumentation mérite une relecture. Ce chiffre vient d'un seul auteur ; il sert d'alerte, pas de norme.

### Le cas des frameworks d'intégration

Un framework d'intégration (Spring Integration, par exemple) change le grain par défaut, dans les deux sens :

- **Trop fin.** Le framework peut observer tout seul chaque composant d'un flux. Si on lui demande de tout observer, chaque étape, mais aussi chaque canal et chaque point d'écoute (un log intercalé dans le flux) a son span. On restreint l'observation aux étapes nommées pour retrouver un span par étape métier.
- **Trop pauvre.** Sans agent, avec la seule instrumentation native du framework, seuls l'entrée et les appels sortants que le framework connaît ont un span. Un client SOAP, par exemple, n'en crée aucun : il faut un intercepteur qui ouvre le span `CLIENT` et envoie `traceparent`. Une lecture en base (une table de transcodage) n'apparaît pas non plus sans instrumentation dédiée.

Dans les deux cas, on règle le grain sur la même règle : une étape d'intégration qui sort du service a son span, une transformation en mémoire n'en a pas.

## Niveau 3 : métriques métier

Une trace raconte une requête ; une métrique raconte le système. Le compteur `bookings` du niveau 2 porte l'issue de chaque réservation, et Grafana en trace le débit par issue :

[![Graphe Prometheus dans Grafana : réservations par seconde et par issue sur 15 minutes. confirmed oscille entre 1,7 et 3,4 par seconde, price_changed autour de 0,3, error autour de 0,15.](/img/otel-lab/metrique-bookings.png)](pathname:///img/otel-lab/metrique-bookings.png)

*Les issues de réservation par seconde. Sur 15 minutes de lab : 2 600 confirmées (84 %), 322 prix modifiés (10 %), 162 erreurs (5 %), conformes aux probabilités simulées.*

La règle qui compte : un label de métrique prend un **petit nombre de valeurs**. `booking.outcome` en a trois. Le PNR, l'offre ou l'identifiant client n'ont rien à faire dans une métrique : chaque valeur distincte crée une série temporelle. Ils vont dans les attributs de spans, qui eux supportent la cardinalité.

L'agent produit en plus, sans code, les métriques HTTP standard (`http.server.request.duration`), celles de la JVM et celles des clients Kafka.

## Niveau 4 : logs corrélés

L'agent capture les logs applicatifs et les exporte en OTLP avec le `trace_id` et le `span_id` du span courant. Une recherche dans Loki sur un seul `trace_id` ramène les logs des **deux** services qui ont traité la réservation :

[![Grafana Loki : deux lignes pour le même trace_id, dont « Notification envoyée au voyageur pour le PNR 1CCE90 » émise par notification-service. Le détail du log montre un lien Trace vers Tempo, les labels indexés service_name, service_namespace voyage et deployment_environment_name lab, et les métadonnées structurées.](/img/otel-lab/logs-loki.png)](pathname:///img/otel-lab/logs-loki.png)

*Le log de notification-service porte le `trace_id` de la requête reçue par booking-service : le lien « Trace » ouvre directement la trace dans Tempo.*

La corrélation marche dans les deux sens : depuis une trace, le bouton **Related logs** ouvre les logs du span. Plus besoin d'identifiant de corrélation maison, ni de grep sur plusieurs serveurs.

## Niveau 5 : propagation du contexte

La trace du niveau 1 traverse deux frontières : un appel HTTP et un topic Kafka. À chaque saut, l'émetteur **injecte** le contexte, le récepteur l'**extrait** puis crée son span.

[![Diagramme dynamique en style séquence. Participants : l'Assistant (client MCP), l'API gateway, booking-service, le topic Kafka booking.confirmed et notification-service (consumer). 1. L'assistant appelle l'API gateway avec traceparent en HTTP. 2. La gateway transmet l'appel à booking-service avec traceparent en HTTP. 3. booking-service publie sur booking.confirmed, contexte en header Kafka. 4. notification-service fait un poll et relit le header. Annotations : le format traceparent contient version, trace_id, span parent et flags ; pour un message unitaire, le span du consumer est enfant du span producer ; pour un traitement par lot, un span par batch est relié à chaque message par un span link ; un maillon qui ne propage pas (MQ legacy, batch, ETL) coupe la trace en deux.](/img/schemas/otel-propagation.drawio.svg)](pathname:///img/schemas/otel-propagation.drawio.svg)

*Diagramme dynamique C4 : chaque saut extrait le contexte entrant, crée son span, puis injecte le contexte sortant.*

L'en-tête W3C a cette forme :

```text
traceparent: 00-0121bfbcea32925f3ac815b31cf0a0dc-b7ad6b7169203331-01
```

Quatre champs séparés par des tirets : la version (`00`), le `trace_id` (celui de la trace du niveau 1), l'identifiant du span parent, et les flags (`01` : trace échantillonnée).

| Transport | Où voyage le contexte | Qui s'en charge |
| --- | --- | --- |
| HTTP, gRPC | en-tête W3C `traceparent` (et `tracestate`) | instrumentation automatique des clients et serveurs |
| Kafka | headers du record | instrumentation des clients Kafka : injection au `send`, extraction au `poll` |
| JMS, MQ | propriétés du message, si le broker et le client les transportent | à vérifier composant par composant ; souvent à ajouter dans le bridge |
| Batch, fichiers | aucun support natif | identifiant de corrélation métier, ou span link reconstruit à partir d'un identifiant stocké |

Côté consumer, deux modèles :

- **Span enfant** du span producer quand un message déclenche un traitement : c'est le cas du lab, la trace reste continue de la requête à la notification.
- **Span link** quand un traitement regroupe plusieurs messages (batch, agrégation) : un span ne peut avoir qu'un parent, mais il peut porter plusieurs links.

Le **baggage** (W3C Baggage) transporte en plus des paires clé-valeur métier, comme `tenant=acme`. Il voyage en clair dans les en-têtes, y compris vers des tiers : jamais de donnée sensible, et le filtrer à la sortie du système d'information.

## Niveau 6 : interroger : TraceQL, service map, RED

### TraceQL

TraceQL est le langage de requête de Tempo. Il filtre sur les attributs de resource et de span, les événements, la durée et la structure de la trace. Chaque question ci-dessous tient en une requête d'une ligne, à condition que l'instrumentation l'ait préparée :

| Question | Critère de recherche (en mots) | Ce qui le rend possible |
| --- | --- | --- |
| Réservations lentes | service `booking-service`, span `POST /bookings`, durée supérieure à 2 s | un `service.name` stable ; un nom de span fondé sur la route, pas sur l'URL |
| Pannes du pricing | span `booking.reprice` au statut `error` | un span métier au nom générique ; le statut `error` réservé aux pannes techniques |
| Prix modifiés | traces qui contiennent l'événement `price_changed` | le résultat métier tracé en événement, pas en erreur |
| Réservations allées jusqu'à la notification | traces qui contiennent un span de `notification-service` et un span de `booking-service` en réponse 200 | la propagation du contexte à travers Kafka (niveau 5) ; une recherche sur la structure de la trace |

[![Recherche TraceQL dans Grafana Tempo : traces de booking-service sur POST /bookings de plus de 2 secondes. Toutes durent environ 2,54 s.](/img/otel-lab/traceql-lentes.png)](pathname:///img/otel-lab/traceql-lentes.png)

*Les réservations de plus de 2 s : toutes autour de 2,54 s, la signature des 2,5 s de latence injectées dans le pricing.*

Le motif est typique : une métrique dit que le p99 se dégrade ; TraceQL isole les traces concernées ; une trace montre le span responsable.

Ces requêtes reposent sur le grain choisi au niveau 2 : des noms de spans génériques (`booking.reprice`), des attributs pour le contexte, des événements pour les jalons. Avec un identifiant dans le nom du span, la deuxième recherche ne trouverait rien.

### Service map

Tempo calcule, à partir des spans, un graphe des appels entre services et des métriques RED par route, sans configuration côté application :

[![Service map dans Grafana Tempo : tableau des routes avec débit, taux d'erreur et durée p90 (GET /prices/{offerId} 3,26 requêtes par seconde, 0,16 en erreur ; POST /bookings 3,26 requêtes par seconde, p90 246 ms), et graphe user → booking-service (270 ms par requête, 3,22 req/s) → pricing-service (262 ms, 3,26 req/s) et notification-service (30,6 ms, 2,78 req/s).](/img/otel-lab/service-map.png)](pathname:///img/otel-lab/service-map.png)

*La carte des services, déduite des traces : booking appelle pricing en HTTP et notification via Kafka. Le liseré rouge des nœuds représente la part d'erreurs.*

La carte vient des spans `CLIENT`/`SERVER` et `PRODUCER`/`CONSUMER` appariés. Elle révèle aussi ce qui n'était pas documenté : une dépendance inattendue apparaît dès qu'elle est appelée.

### Dashboard RED

L'image LGTM installe un dashboard **RED** (Rate, Errors, Duration) construit sur les métriques HTTP standard de l'agent :

[![Dashboard RED Metrics dans Grafana : request rate qui monte jusqu'à environ 6,5 requêtes par seconde, error rate entre 4 et 5,5 %, et histogramme des durées.](/img/otel-lab/red-dashboard.png)](pathname:///img/otel-lab/red-dashboard.png)

*Les trois signaux RED, sans une ligne de code : ils reposent sur `http.server.request.duration`, nommé par les semantic conventions.*

Ce dashboard fonctionne pour n'importe quel service instrumenté par OTel, quel que soit son langage : c'est l'effet concret des conventions communes.

## Niveau 7 : en production : Collector et échantillonnage

Dans le lab, les services exportent directement vers le Collector intégré à l'image LGTM. En production, la topologie s'étoffe.

### Le pipeline

[![Diagramme de containers du pipeline OpenTelemetry. Groupe « Applications instrumentées » : booking-service (Java, agent OpenTelemetry, zéro code), MCP server (Spring Boot, Micrometer, OTel) et disruption-agent (SDK OpenTelemetry, spans métier manuels). Deux containers OpenTelemetry Collector : le Collector agent (DaemonSet, un par nœud ; receiver OTLP, batch, attributs Kubernetes) et le Collector gateway (pool central ; load balancing par trace_id, tail sampling, masquage des PII, routage par tenant, quotas). Groupe « Backends (au choix) » : les stockages Traces (Tempo ou Jaeger), Métriques (Prometheus ou Mimir), Logs (Loki ou Elastic) et le système externe APM du marché. Relations : chaque application exporte en OTLP vers le Collector agent ; le Collector agent relaie en OTLP au Collector gateway ; la gateway exporte les traces, les métriques et les logs vers leurs stockages, et exporte en OTLP vers l'APM du marché.](/img/schemas/otel-pipeline.drawio.svg)](pathname:///img/schemas/otel-pipeline.drawio.svg)

*Diagramme de containers C4 : le code ne dépend que de l'API ; la politique (échantillonnage, masquage, destination) vit dans les Collectors.*

1. **Dans l'application**, le SDK crée les spans, les métriques et les logs, les regroupe en lots et les exporte en OTLP.
2. **Le Collector agent**, au plus près des applications (un par nœud Kubernetes en DaemonSet, ou en sidecar), absorbe les pics, ajoute les attributs de l'infrastructure (pod, namespace, nœud) et relaie.
3. **Le Collector gateway**, central, applique les règles d'entreprise : échantillonnage en fin de trace, masquage, routage, quotas.
4. **Les backends** stockent et affichent. Le même flux peut partir vers plusieurs destinations, ce qui facilite une migration d'outil.

La gateway applique ses règles dans un ordre fixe. Exemple d'une gateway qui garde toutes les erreurs, toutes les traces lentes et un échantillon du reste, et qui supprime un attribut sensible :

| Étape de la gateway | Règle | Pourquoi |
| --- | --- | --- |
| 1. Limiteur de mémoire, en tête | refuser des données quand la mémoire approche de sa limite (80 %), avant tout autre traitement | un pic dégrade la collecte au lieu d'arrêter le Collector |
| 2. Suppression d'attribut sensible | supprimer l'email du passager, et toute donnée personnelle listée | la donnée ne quitte pas la gateway, même si une équipe trace trop |
| 3. Tail sampling | attendre 10 s que la trace soit complète, puis garder 100 % des traces en erreur, 100 % de celles qui dépassent 2 s et 5 % du reste | la décision se prend en connaissant l'issue : aucun cas intéressant n'est perdu |
| 4. Lots | regrouper les spans avant l'envoi | moins d'appels réseau, meilleur débit vers le backend |
| 5. Export | OTLP vers le backend de traces (Tempo dans le lab) | changer de backend revient à changer cette destination, sans toucher aux applications |

Appliquée au trafic du lab, cette politique garderait les 5 % de pannes, les 5 % de traces à 2,5 s, et 5 % du reste : environ 15 % des traces au lieu de 100 %, sans perdre un seul cas intéressant. Les seuils sont des points de départ à calibrer sur le trafic réel.

### Le coût : moins de spans ou moins de traces

Le volume de traces se règle à deux endroits, qui ne se remplacent pas :

| Levier | Ce qu'il réduit | Où | Ce qu'il ne fait pas |
| --- | --- | --- | --- |
| Le grain (niveau 2) | le nombre de spans **par trace** | dans le code et la configuration de l'instrumentation | il ne réduit pas le nombre de requêtes tracées |
| L'échantillonnage | le nombre de **traces** gardées | SDK (head) ou gateway (tail) | il ne rend pas lisible une trace de quatre cents spans |
| Le filtrage dans le Collector | des spans connus pour être du bruit (health checks, par exemple) | gateway, règle de filtrage | il corrige après coup ce que le grain aurait dû éviter |

On commence par le grain, puis on échantillonne : une trace bien découpée coûte moins cher et se garde plus volontiers.

La gateway est aussi le dernier rempart pour la donnée : une exception enregistrée sur un span peut citer la donnée traitée (voir les pièges). La suppression d'attribut ci-dessus agit sur les attributs des spans ; le texte d'une exception est porté par l'**événement** `exception`, qu'il faut nettoyer aussi : dans la gateway, ou mieux, dans l'application avant l'export.

### L'échantillonnage

| Stratégie | Où se prend la décision | Avantage | Limite |
| --- | --- | --- | --- |
| Head sampling | au début de la trace, dans le SDK, par un ratio appliqué au `trace_id` | simple, ne coûte rien en aval | décide avant de savoir si la requête échoue : les erreurs rares se perdent |
| Tail sampling | dans le Collector gateway, une fois la trace complète | garde 100 % des erreurs et des traces lentes | tous les spans d'une trace doivent atteindre la même instance : load balancing par `trace_id`, mémoire tampon |
| Les deux | head large (par exemple 50 %) puis tail | réduit le volume avant la gateway | réglage en deux endroits |

Le principe **ParentBased** est indispensable : un service respecte la décision d'échantillonnage prise en amont, sinon une trace est gardée à moitié.

### Trois voies d'instrumentation

L'agent du lab est une voie parmi trois, pour un parc Java et Spring :

| Voie | Principe | Surcoût | Quand la choisir |
| --- | --- | --- | --- |
| Agent OpenTelemetry (le lab) | attaché au processus au démarrage, il instrumente les frameworks connus sans dépendance dans le code | démarrage plus long, un peu de CPU et de mémoire en continu : à mesurer sur les services sensibles à la latence ou redémarrés souvent | parc existant à instrumenter vite, sans toucher au build |
| Micrometer Tracing avec export OTel | l'API d'observation de Spring, exportée au format OTel | faible, compilé dans l'application ; couverture limitée à ce que Spring instrumente | équipe déjà sur Micrometer et Actuator |
| Starter Spring Boot d'OpenTelemetry | l'instrumentation OTel embarquée comme une dépendance | pas d'agent ; démarrage proche de l'application nue, compatible avec la compilation native | parc à homogénéiser sans agent, ou images natives |

Dans les trois cas, les spans et les métriques métier s'ajoutent dans le code, comme au niveau 2, et la configuration reste hors du code.

## Niveau 8 : application : la plateforme de voyage

### Le parcours tracé

Le lab simplifie le parcours réel. Sur la plateforme complète, une réservation pilotée par un assistant donne :

| Étape | Span | Attributs utiles |
| --- | --- | --- |
| Appel de l'assistant | `SERVER` sur le MCP server (`tools/call create_booking`) | outil, tenant, statut du contrat (`PENDING_APPROVAL`, `CONFIRMED`) |
| Contrôle d'idempotence | `CLIENT` vers Postgres | `db.system`, hit ou miss (pas la clé elle-même en métrique) |
| Repricing | span métier `booking.reprice`, puis `CLIENT` HTTP vers le pricing | source tarifaire, écart de prix en événement |
| Saga | un span par étape de workflow (hold, paiement, ticketing) | étape, tentative, compensation déclenchée |
| Publication | `PRODUCER` vers `booking.confirmed` | `messaging.system=kafka`, `messaging.destination.name` |
| Notification | `CONSUMER` enfant du producer | délai entre publication et traitement |

La partie propre aux appels de modèle et aux tool calls (spans `chat` et `execute_tool`, tokens, coût par tâche) suit les conventions GenAI et est détaillée dans [Observabilité des agents](./observabilite-agents.md).

### Les décisions

| Sujet | Décision | Justification |
| --- | --- | --- |
| Topologie | Collector agent par nœud, gateway centrale en pool | l'agent absorbe les pics ; la gateway porte les règles communes et le tail sampling |
| Échantillonnage | tail : 100 % des erreurs, 100 % des traces au-delà de 2 s, 100 % des écritures (`create_booking`), 5 % du reste | une réservation est rare et coûteuse à diagnostiquer ; une recherche est fréquente et peu risquée |
| Grain | un span par entrée, par appel sortant et par étape de saga ; pas de span pour le mapping ou la validation ; identifiants en attributs | une réservation se lit en une vingtaine de spans au plus, et TraceQL trouve tout par attribut |
| Erreurs métier | `PRICE_CHANGED`, refus de politique : événement ou attribut, jamais statut `ERROR` | les alertes et le tail sampling restent centrés sur les pannes techniques |
| Métriques | dimensions bornées : issue, route, tenant ; jamais PNR ou identifiant client | coût et performance du backend de métriques |
| PII | masquage dans la gateway : nom du passager, email, numéro de passeport, moyen de paiement | défense en profondeur : même si une équipe trace trop, la donnée ne quitte pas la gateway |
| Multi-tenant | `tenant` en attribut de resource, routage et quotas par tenant dans la gateway | un client bruyant ne sature pas le budget des autres |
| Legacy TIBCO EMS | le bridge recopie `traceparent` dans une propriété du message ; à défaut, span link reconstruit à partir du numéro de réservation | sans cela, la trace s'arrête au premier système existant |
| Noms d'attributs métier | un espace de noms par domaine, possédé par l'équipe du domaine (`booking.*` par l'équipe réservation) ; un registre des attributs, versionné, à côté des semantic conventions ; une revue pour toute nouvelle clé | sans propriétaire, deux équipes nomment différemment la même donnée : requêtes, dashboards et règles de masquage divergent |
| Rétention | traces : quelques jours ; métriques : longues ; audit des écritures : hors OTel, dans un journal dédié | la télémétrie sert au diagnostic, pas à la preuve |

## Compromis et alternatives

| Option | Avantages | Inconvénients | Quand la choisir |
| --- | --- | --- | --- |
| OTel + Collector + backends open source (Tempo, Loki, Prometheus/Mimir) | pas de verrouillage, coût maîtrisé, un seul standard | plusieurs composants à opérer (Collector, stockage, Grafana) | parc hétérogène, équipe plateforme en place |
| OTel + APM du marché en backend | instrumentation standard, analyse clé en main | coût à l'ingestion à surveiller | besoin d'outillage avancé sans opérer le stockage |
| Agent propriétaire d'un APM | mise en route la plus rapide, fonctions exclusives | verrouillage, propagation propre à l'outil aux frontières | périmètre restreint, contrat déjà en place |
| Micrometer seul (métriques) + logs corrélés | simple, natif Spring | pas de trace distribuée : on voit qu'il y a un problème, pas où | petit système, peu de sauts réseau |
| Export direct de l'application vers le backend, sans Collector | moins de composants | politique (masquage, sampling, routage) dispersée dans chaque service, redéploiement à chaque changement | prototype, PoC, lab |

## Pièges

| Piège | Conséquence | Correction |
| --- | --- | --- |
| Identifiant unique en label de métrique (`user_id`, `pnr`, `idempotency_key`) | explosion de la cardinalité, coût et lenteur du backend de métriques | identifiants dans les attributs de spans ; métriques sur des dimensions bornées |
| Un maillon qui ne propage pas (bridge MQ, thread pool, appel asynchrone) | trace coupée, diagnostic impossible au-delà | tester la propagation de bout en bout en recette ; propager le contexte dans les exécuteurs asynchrones |
| Span métier non rattaché au contexte courant | les spans automatiques ne s'y rattachent pas, l'arbre est plat | faire du span métier le contexte courant pendant toute l'étape |
| Tail sampling sans load balancing par `trace_id` | chaque instance de gateway voit une partie de la trace et décide au hasard | répartition par `trace_id` devant les gateways |
| Un span par méthode, par étape interne ou par élément de boucle | trace illisible, coût de stockage multiplié | spans aux frontières et aux étapes métier ; attributs et événements pour le reste (voir [Combien de spans ?](#combien-de-spans-)) |
| Identifiant dans le nom du span (`booking.reprice 4711`) | un nom distinct par requête : regroupements et requêtes TraceQL inutilisables | nom générique, identifiant en attribut |
| Framework d'intégration qui observe tous ses composants | un span par canal et par wire-tap, la trace se noie | observer les étapes nommées seulement |
| Texte d'exception exporté tel quel (exception enregistrée sur le span, description du statut) | une exception peut citer la donnée traitée : un framework d'intégration recopie le message en échec dans son texte, un parser cite la valeur refusée ; la donnée part dans la trace | retirer le message d'exception et la description du statut avant l'export (dans l'application ou dans la gateway), garder le type d'exception et la pile |
| Erreurs métier attendues marquées `ERROR` | bruit dans les alertes, traces inutiles conservées | statut `ERROR` pour les erreurs techniques ; événement ou attribut pour les résultats métier |
| PII dans les attributs et les logs | fuite vers un outil tiers, sujet RGPD | règles de nommage, masquage dans la gateway, revue des attributs |
| Noms d'attributs métier inventés par chaque équipe | `booking.id` ici, `reservation_id` ailleurs : recherches incomplètes, masquage qui rate une clé | espace de noms par domaine, registre des attributs, revue de toute nouvelle clé |
| Attributs de resource par défaut non relus | l'agent exporte par défaut la ligne de commande du processus, avec chemins, voire secrets passés en argument | relire et désactiver les attributs de resource par défaut, comme la ligne de commande du processus, ou les supprimer dans la gateway |
| Baggage utilisé comme un contexte métier riche | données en clair dans les en-têtes, propagées vers des tiers | baggage minimal et filtré en sortie |
| Versions des semantic conventions non épinglées | dashboards cassés après une mise à jour qui renomme un attribut | épingler les versions, migrer de façon planifiée |
| Collector sans limiteur de mémoire | arrêt brutal du Collector lors d'un pic | limiteur de mémoire en tête du pipeline, dimensionnement et autoscaling |
| `grafana/otel-lgtm` utilisé en production | pas de haute disponibilité, stockage local au conteneur | réservé au poste de développement et aux démos ; en production, Tempo, Loki et Mimir déployés séparément ou une offre managée |

## Questions d'architecte

1. **Quelle différence entre OpenTelemetry et Jaeger, Tempo ou Prometheus ?** OTel instrumente et transporte ; Jaeger, Tempo et Prometheus stockent et affichent. OTel rend le backend interchangeable.
2. **Que donne l'instrumentation automatique, et que faut-il écrire à la main ?** L'agent couvre HTTP, Kafka, les accès base, les logs et les métriques techniques ; le métier (étapes, décisions, issues, écarts de prix) s'ajoute avec l'API, en quelques éléments choisis.
3. **Comment suivre une requête à travers Kafka ?** Le producer injecte `traceparent` dans les headers du record, le consumer l'extrait : span enfant pour un message unitaire, span link pour un batch.
4. **Head ou tail sampling ?** Tail pour garder toutes les erreurs et les traces lentes, au prix d'une gateway avec load balancing par `trace_id` ; head pour réduire le volume en amont.
5. **Pourquoi un Collector plutôt qu'un export direct ?** Découplage du backend, masquage centralisé, sampling, routage par tenant, résilience (batch, retry, mémoire tampon), changement de politique sans redéployer les applications.
6. **Combien de spans pour une requête ?** Pas de nombre officiel : un span par entrée, par appel sortant (un par tentative) et par étape métier qui peut être lente ou échouer seule ; le contexte en attributs, les jalons en événements. Au-delà d'une vingtaine de spans pour une requête simple, on relit.
7. **Qui décide des noms ?** `service.name` et les attributs métier sont des contrats : une convention par domaine, un propriétaire par espace de noms, un registre et une revue. Sinon les recherches et le masquage ratent des clés.
8. **Comment éviter que l'observabilité devienne une fuite de données ?** Règles de nommage des attributs, relecture des attributs par défaut, masquage dans la gateway, baggage minimal, rétention courte des traces, audit des écritures hors de la télémétrie.

## Voir aussi

- [Observabilité des agents](./observabilite-agents.md) : ce que cette page devient pour un agent : spans d'un tour, conventions GenAI, tokens, TTFT, coût par tâche, PII dans le contenu des échanges, échantillonnage et SLO d'un système agentique.
- [Agents et Kafka](../integration/agents-kafka.md) : headers, outbox et audit dans une architecture événementielle.
- [Exécution durable avec Temporal](../integration/execution-durable-temporal.md) : tracer les étapes d'une saga.
- [Intégration d'un MCP server](../protocoles/integration-mcp-server.md) : une seule trace de l'appel MCP au backend.
- [Gouvernance, audit et multi-tenancy](../securite-identite/gouvernance-audit-multitenancy.md) : la différence entre télémétrie et audit.

## Sources

- [Documentation OpenTelemetry](https://opentelemetry.io/docs/)
- [Spécification OpenTelemetry](https://opentelemetry.io/docs/specs/otel/)
- [Semantic conventions](https://opentelemetry.io/docs/specs/semconv/)
- [OpenTelemetry Collector](https://opentelemetry.io/docs/collector/)
- [Agent Java OpenTelemetry](https://opentelemetry.io/docs/zero-code/java/agent/)
- [Tail sampling processor (collector-contrib)](https://github.com/open-telemetry/opentelemetry-collector-contrib/tree/main/processor/tailsamplingprocessor)
- [Semantic conventions des spans HTTP](https://opentelemetry.io/docs/specs/semconv/http/http-spans) : un span par tentative d'envoi
- [Semantic conventions des spans de messaging](https://opentelemetry.io/docs/specs/semconv/messaging/messaging-spans/)
- [Dapper, a Large-Scale Distributed Systems Tracing Infrastructure (Google)](https://research.google/pubs/dapper-a-large-scale-distributed-systems-tracing-infrastructure/)
- [Tracing Span Design: How Many Is Too Many](https://www.webstackbuilders.com/articles/opentelemetry-span-design-granularity-overhead)
- [Distributed Tracing: Setup Without Span Overload](https://meetmycto.com/guides/rag-vector-distributed-tracing-opentelemetry)
- [Structured Events Are the Basis of Observability (Honeycomb)](https://www.honeycomb.io/blog/structured-events-basis-observability)
- [W3C Trace Context](https://www.w3.org/TR/trace-context/)
- [W3C Baggage](https://www.w3.org/TR/baggage/)
- [grafana/otel-lgtm](https://github.com/grafana/docker-otel-lgtm)
- [TraceQL](https://grafana.com/docs/tempo/latest/traceql/)
- [Service graph de Tempo](https://grafana.com/docs/tempo/latest/metrics-generator/service_graphs/)
