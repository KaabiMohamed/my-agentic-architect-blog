---
title: "Identité des agents : OAuth2 et délégation"
sidebar_label: Identité et délégation
sidebar_position: 5
description: "Utilisateur, client, workload : OAuth 2.1, audience, token exchange (RFC 8693), claim act et CIBA pour qu'un agent agisse au nom de quelqu'un sans son token complet."
---

# Identité des agents : OAuth2 et délégation

La délégation est le mécanisme par lequel un agent obtient le droit d'agir **au nom** d'un utilisateur, pour une audience, un scope et une durée limités, sans jamais détenir les droits complets de cet utilisateur.

:::tip En bref
- Trois identités distinctes à chaque appel : l'**utilisateur** (au nom de qui), le **client** (l'application ou l'assistant qui a obtenu le consentement), le **workload** (le processus qui exécute réellement l'appel).
- Un access token est émis pour **une audience** (RFC 8707) et quelques scopes. Un token émis pour un service est refusé par les autres.
- À chaque saut, le token entrant est **échangé** (RFC 8693) contre un token plus étroit : `subject_token` pour l'utilisateur, `actor_token` pour le workload, claim `act` dans le résultat.
- Le token de l'utilisateur ne traverse jamais la chaîne tel quel : ni passthrough, ni clé partagée, ni compte de service tout-puissant.
- L'accord pour une action engageante est obtenu **hors du modèle**, par un canal que l'agent ne contrôle pas, par exemple CIBA.
:::

## Le concept

### Trois identités, trois questions

| Identité | Question | Exemple voyage | Porté par |
| --- | --- | --- | --- |
| Utilisateur (*subject*) | au nom de qui agit-on ? | le voyageur `u-123` | claim `sub` |
| Client | quelle application a obtenu le consentement ? | l'assistant IA externe | claim `client_id` (RFC 9068) |
| Workload (*actor*) | quel processus exécute l'appel ? | le MCP server voyage en production | claim `act`, certificat mTLS, SPIFFE ID |

Confondre ces trois identités produit les failles classiques : un backend qui ne sait pas pour quel voyageur il réserve, un audit qui ne dit pas quel agent a agi, un token qui ouvre tout parce qu'il appartient à un compte technique.

### Workload identity

Un agent n'est pas une personne : c'est un processus. Son identité ne doit pas reposer sur un secret statique copié dans une variable d'environnement, mais sur une **workload identity** attestée par la plateforme d'exécution :

- un certificat X.509 de courte durée, présenté en mTLS (voir [mTLS](./mtls.md)) ;
- un SPIFFE ID (`spiffe://voyage.example/ns/prod/sa/mcp-voyage`) et son SVID, X.509 ou JWT, délivré par SPIRE ou un service mesh ;
- le token de service account projeté par Kubernetes, ou la fédération d'identité du cloud.

La workload identity répond à « quel code tourne ici ». Elle ne dit rien de l'utilisateur. Elle sert d'`actor_token` lors d'un token exchange, et d'authentification client auprès du serveur d'autorisation.

### Le vocabulaire OAuth utile

| Terme | Sens pour un agent |
| --- | --- |
| OAuth 2.0 / 2.1 | cadre d'autorisation déléguée. OAuth 2.1, en cours de standardisation à l'IETF, consolide les bonnes pratiques : PKCE obligatoire, plus de flux implicite ni de mot de passe transmis au client. |
| OIDC | couche d'identité au-dessus d'OAuth. L'**ID token** est destiné au client ; il n'est jamais présenté à une API. |
| Rôles | l'**authorization server** (l'identity provider) authentifie l'utilisateur, recueille le consentement et émet les tokens ; le **resource server** (l'API) valide les tokens et n'en émet jamais ; le **client** obtient le token et le présente. |
| Client public ou confidentiel | un client confidentiel (un backend) garde un secret ; un client public (application de bureau, CLI, application mobile) ne le peut pas. |
| Authorization code + PKCE | flux standard quand un utilisateur est en jeu : le client reçoit un code à usage unique, puis l'échange contre un token. PKCE (RFC 7636) lie la demande initiale à cet échange : un code intercepté est inutilisable. Obligatoire en OAuth 2.1, indispensable pour un client public. |
| Métadonnées de l'authorization server | document publié par l'authorization server (RFC 8414) : endpoints `authorize` et `token`, méthodes supportées. Le client s'y configure sans réglage manuel. |
| Scope | ce que le token permet : `trips.read`, `trips.book`. Un scope par outil ou par capacité. |
| Audience (`aud`) | le service qui doit accepter le token (claim JWT, RFC 7519). Le client la demande explicitement par un **resource indicator**, le paramètre `resource` (RFC 8707) : l'URI de la ressource devient l'audience du token. |
| Refresh token | token de longue durée qui permet au client d'obtenir de nouveaux access tokens sans redemander le consentement. Il reste chez le client. |
| Consentement | l'accord de l'utilisateur pour un client et des scopes ; il se donne à l'identity provider, pas dans la conversation. |
| Short-lived token | token de quelques minutes : une fuite a une portée limitée dans le temps. Durée à calibrer selon la latence des parcours. |
| Token exchange (RFC 8693) | échange d'un token contre un autre, plus étroit, auprès d'un Security Token Service (STS). |
| `act` | claim qui identifie l'acteur courant ; des `act` imbriqués gardent la trace des acteurs précédents. |
| `may_act` | claim d'un token d'utilisateur qui désigne qui a le droit d'agir en son nom. |
| CIBA | flux OpenID où le client demande une authentification ou un accord, et l'utilisateur répond sur un autre appareil. |

### Valider un access token

Un resource server vérifie chaque token, à chaque requête. Le token voyage dans le header `Authorization: Bearer`, jamais dans l'URL : une URL finit dans les logs, l'historique et les proxies.

| Contrôle | Ce qu'il écarte | Réponse en cas d'échec |
| --- | --- | --- |
| Signature et émetteur (`iss`), via les clés publiées (JWKS) de l'authorization server, ou introspection pour un token opaque | token forgé, token d'un autre identity provider | `401` |
| Expiration (`exp`) | token périmé ou rejoué tardivement | `401` |
| Audience (`aud`) égale à l'URI du service | token émis pour un autre service | `401` |
| Scope requis par l'opération appelée | droit non accordé | `403`, `insufficient_scope` |

Le contrôle d'audience est celui qu'on oublie le plus. Sans lui, n'importe quel token valide du même identity provider ouvre le service.

| Format du token | Compromis | Quand |
| --- | --- | --- |
| JWT validé localement, JWKS en cache | aucun appel à l'identity provider par requête ; un token reste valide jusqu'à son expiration, même révoqué | cas par défaut, avec des durées de vie courtes |
| Token opaque et introspection | révocation immédiate ; un appel réseau par requête, ou un cache qui réintroduit un délai | révocation instantanée exigée, volume d'appels modéré |

## Le problème résolu

Un agent agit à plusieurs sauts de l'utilisateur : assistant, puis MCP server, puis backend, parfois un second agent par [A2A](../protocoles/a2a.md). Sans délégation explicite, il ne reste que de mauvaises options :

- **le token de l'utilisateur passé tel quel** : chaque saut détient tous les droits de l'utilisateur, pour toutes les audiences, et peut les rejouer ailleurs ;
- **une clé d'API partagée** : le backend ne sait plus pour qui il agit ; l'audit s'arrête à « l'agent » ;
- **un compte de service tout-puissant** : le least privilege disparaît, une prompt injection réussie hérite de tous les droits du compte.

Le risque propre aux agents aggrave ces failles : le modèle choisit lui-même ses tool calls, et son contexte contient du contenu non fiable. La seule défense solide est que les droits disponibles à chaque saut soient, par construction, **ceux de cette tâche et rien de plus**. Le prompt ne peut pas garantir cela ; le token peut.

## Comment ça marche

[![Diagramme dynamique C4 du token exchange. Éléments : le voyageur (personne, sub = u-123), l'assistant IA (container agent, client OAuth), l'authorization server externe (IdP et STS), et dans la plateforme de voyage le MCP server voyage (workload mcp-voyage) et la Booking API (system of record), puis le système externe GDS / NDC. Relations : 1, le voyageur se connecte et consent auprès de l'authorization server ; 2, celui-ci délivre T1 à l'assistant (audience du MCP server, scopes trips.read et trips.book) ; 3, l'assistant fait un tools/call avec T1 ; 4, le MCP server échange T1 (RFC 8693), avec sa workload identity comme actor_token et booking-api comme resource ; 5, l'authorization server renvoie T2 (audience booking-api, scope trips.book, claim act) ; 6, le MCP server réserve avec T2 auprès de la Booking API ; 7, la Booking API réserve auprès du GDS avec les credentials de la plateforme](/img/schemas/identite-token-exchange.drawio.svg)](pathname:///img/schemas/identite-token-exchange.drawio.svg)

*Diagramme dynamique C4 : à chaque saut, une audience et un scope plus étroits ; le token d'origine ne quitte pas le service qui l'a reçu.*

### 1. Le consentement, puis T1

Le voyageur se connecte et consent auprès de l'identity provider (authorization code + PKCE). Le client demande un token pour **une seule ressource**, en la désignant par le paramètre `resource` (RFC 8707).

T1 porte `aud = https://mcp.voyage.example`, `sub = u-123`, `client_id = assistant`, `scope = trips.read trips.book`, et une expiration courte. Présenté à la Booking API, il est refusé : ce n'est pas son audience.

### 2. Le token exchange au saut suivant

Le MCP server valide T1 (signature, `iss`, `aud`, `exp`, scope de l'outil appelé : voir [Valider un access token](#valider-un-access-token)). Pour appeler la Booking API, il n'envoie pas T1 : il l'échange auprès du STS, en s'authentifiant avec sa propre identité.

| Paramètre | Rôle | Pourquoi |
| --- | --- | --- |
| `subject_token` | T1, le token reçu de l'assistant | Dit au nom de qui l'on agit : le voyageur reste le sujet du token suivant. |
| `actor_token` | la workload identity du MCP server (par exemple un JWT-SVID) | Dit qui agit : le STS l'inscrit dans le claim `act`, et l'audit sait quel service a agi. |
| `resource` | l'audience visée : la Booking API | Le token obtenu n'est valable que pour ce service ; présenté ailleurs, il est refusé. |
| `scope` | `trips.book` | Le strict nécessaire pour ce saut, sous-ensemble du scope de T1. |

Le STS applique sa politique : cet acteur peut-il agir pour ce sujet, vers cette ressource, avec ce scope ? Le scope demandé doit être un sous-ensemble de celui de T1. Il renvoie T2 :

```json
{
  "iss": "https://auth.voyage.example",
  "sub": "u-123",
  "aud": "https://booking-api.voyage.example",
  "scope": "trips.book",
  "client_id": "assistant",
  "act": { "sub": "spiffe://voyage.example/ns/prod/sa/mcp-voyage" },
  "exp": 1765190700
}
```

### 3. Le claim `act` et les chaînes multi-sauts

RFC 8693 distingue deux sémantiques :

| | Impersonation | Délégation |
| --- | --- | --- |
| Token résultant | indiscernable d'un token de l'utilisateur | porte l'utilisateur (`sub`) **et** l'acteur (`act`) |
| Le backend sait qu'un agent agit | non | oui |
| Usage pour un agent | à éviter | par défaut |

Si la Booking API appelle à son tour un service de paiement au nom du voyageur, elle échange T2 de la même manière. Le token suivant porte un `act` imbriqué :

```json
"act": {
  "sub": "spiffe://voyage.example/ns/prod/sa/booking-api",
  "act": { "sub": "spiffe://voyage.example/ns/prod/sa/mcp-voyage" }
}
```

Selon la RFC, seul l'acteur de premier niveau compte pour les décisions d'accès ; les acteurs imbriqués sont informatifs. Ils servent à l'audit : la chaîne complète « voyageur, via assistant, via MCP server, via Booking API » est reconstituable.

Le dernier saut vers un système externe (GDS, agrégateur NDC) se fait souvent avec les **credentials de la plateforme**, car le fournisseur ne connaît pas le voyageur. La délégation s'arrête là où la plateforme assume la responsabilité de l'appel ; l'audit, lui, garde le `sub`.

### 4. L'accord hors du modèle : CIBA

Un scope `trips.book` dit que l'assistant **peut** réserver ; il ne dit pas que le voyageur accepte **cette** réservation à **ce** prix. Cet accord ne peut pas venir de la conversation : le modèle pourrait l'halluciner ou y être poussé par une prompt injection.

CIBA (*Client-Initiated Backchannel Authentication*) donne un canal séparé : l'accord est demandé sur un autre appareil que celui de la conversation, typiquement le téléphone du voyageur, avec un message qui décrit l'opération (« Réserver CDG → JFK, 18/12, 612 EUR »). Le service n'obtient le résultat que de l'identity provider, jamais du modèle.

Pour lier l'accord au contenu exact de l'opération, les **Rich Authorization Requests** (RFC 9396) décrivent l'action dans `authorization_details` (type, montant, devise, référence de l'offre) plutôt que dans un scope générique.

### 5. Les tokens contraints à l'émetteur

Un bearer token volé est utilisable par n'importe qui jusqu'à son expiration. Deux mécanismes le lient à une clé détenue par le client : le mTLS (RFC 8705) et DPoP (RFC 9449). Ils sont utiles pour les tokens qui sortent du périmètre de la plateforme, en particulier T1 détenu par un assistant externe.

## Application : assistant de voyage IA

Le scénario de référence du [cas d'usage voyage](../cas-usage-voyage/index.md), vu sous l'angle des tokens.

| Saut | Appelant | Token présenté | `aud` | Scope | Acteur |
| --- | --- | --- | --- | --- | --- |
| 1 | assistant externe | T1 | MCP server voyage | `trips.read trips.book` | (client `assistant`) |
| 2 | MCP server | T2 (exchange) | Booking API | `trips.book` | `mcp-voyage` |
| 3 | Booking API | T3 (exchange) | Payment API | `payments.charge` + `authorization_details` (montant) | `booking-api`, puis `mcp-voyage` imbriqué |
| 4 | Booking API | credentials plateforme | GDS / NDC | — | la plateforme |

Décisions et justifications :

- **Un scope par outil** (voir [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)) : un assistant qui n'a obtenu que `trips.read` peut chercher et revalider des prix, jamais réserver.
- **Le MCP server est resource server pour T1 et client du STS pour T2** (voir [Intégrer un MCP server](../protocoles/integration-mcp-server.md)). La spécification MCP interdit de relayer au backend le token reçu du client (*token passthrough*, voir [pourquoi](./mcp-authorization.md#pourquoi-le-token-passthrough-est-interdit)).
- **`payments.charge` n'est jamais demandé au consentement initial.** Il n'apparaît qu'après une approval CIBA, dans un token de quelques minutes, lié au montant via `authorization_details`. Si le repricing change le prix, l'approval ne vaut plus.
- **Voyageur d'entreprise et agence (TMC)** : un agent de l'agence peut agir pour plusieurs voyageurs. Le claim `may_act` du token du voyageur, ou la politique du STS, dit quel acteur est autorisé ; le token résultant porte le voyageur en `sub` et l'agent en `act`.
- **Durées** : quelques minutes pour T2 et T3, à calibrer sur la durée réelle d'un tool call ; le MCP server peut mettre en cache un token échangé par couple (sujet, audience, scope) jusqu'à peu avant son expiration, pour ne pas solliciter le STS à chaque appel.
- **Révocation** : quand le voyageur retire son consentement, les nouveaux échanges échouent au STS ; les tokens déjà émis vivent jusqu'à leur expiration. C'est l'argument principal en faveur des durées courtes.

:::caution À vérifier
La prise en charge du grant token exchange varie selon les produits (Spring Security et Spring Authorization Server, Keycloak, IdP du marché) et selon les versions, notamment pour `actor_token` et l'émission du claim `act`. Vérifier sur l'identity provider retenu avant d'en faire une hypothèse d'architecture.
:::

## Compromis et alternatives

| Approche | Le backend sait pour qui | Least privilege | Rayon d'impact d'une fuite | Révocation par utilisateur | Complexité | Quand l'utiliser |
| --- | --- | --- | --- | --- | --- | --- |
| Clé d'API partagée | non | non : tout ou rien | tous les utilisateurs, longue durée | impossible | très faible | PoC sans données réelles ; jamais en production pour agir au nom d'un utilisateur |
| Compte de service (client credentials) | seulement si l'appelant le déclare, sans preuve | par service, pas par utilisateur | tous les utilisateurs, durée du token | impossible | faible | tâches de la plateforme elle-même : synchronisation, batch, appels GDS |
| Token de l'utilisateur passé tel quel | oui | non : toutes les audiences, tous les scopes | tous les droits de l'utilisateur, à chaque saut | oui | faible | à proscrire au-delà du premier saut |
| Token exchange (délégation) | oui, avec la chaîne des acteurs | oui : audience et scope par saut | un service, un scope, quelques minutes | oui, au STS | moyenne : STS, politiques, cache de tokens | défaut pour tout agent qui agit au nom d'un utilisateur |
| Token exchange + CIBA / RAR | oui | oui, jusqu'au montant | une opération précise | oui | élevée | actions engageantes : réservation, paiement, remboursement |

Le token exchange n'est pas gratuit : un aller-retour au STS par saut, un STS à rendre hautement disponible, des politiques d'échange à maintenir. C'est le prix du least privilege vérifiable.

## Pièges

- **Valider la signature mais pas l'audience.** Un token valide pour un autre service est alors accepté : c'est exactement ce que l'audience empêche.
- **Mettre le token dans l'URL ou dans les logs.** Il fuit par les proxies, l'historique et les traces.
- **Présenter l'ID token à une API.** Il atteste une authentification auprès du client ; il n'autorise rien.
- **Des scopes larges « pour simplifier »** (`trips:*`). Un agent compromis hérite de tout. Un scope par capacité, et le droit d'écrire séparé du droit de lire.
- **Un refresh token long donné à l'agent.** L'agent garde alors l'accès bien après la tâche. Préférer des tokens courts, re-dérivés à chaque mission.
- **Le consentement demandé dans la conversation.** « Le voyageur a dit oui » écrit par le modèle n'est pas un consentement ; seul l'identity provider ou un flux CIBA en produit un.
- **L'impersonation par facilité.** Sans `act`, le backend et l'audit ne distinguent plus le voyageur de l'agent qui agit pour lui.
- **Décider sur les `act` imbriqués.** La RFC les réserve à l'information ; la décision porte sur le sujet et l'acteur courant.
- **Des secrets statiques pour les agents.** Une workload identity attestée et renouvelée automatiquement remplace la clé copiée dans la configuration.

## Questions d'architecte

1. **Pourquoi ne pas transmettre le token de l'utilisateur au backend ?** Il est valable pour une autre audience et porte trop de scopes ; chaque saut deviendrait capable de rejouer tous les droits de l'utilisateur.
2. **Quelle différence entre `subject_token` et `actor_token` ?** Le premier dit au nom de qui l'on agit, le second qui agit ; le résultat porte le premier en `sub` et le second en `act`.
3. **Le scope `trips.book` suffit-il pour réserver ?** Non : il autorise la capacité. L'accord sur une réservation précise passe par une approval hors du modèle (CIBA), idéalement liée au montant par `authorization_details`.
4. **Comment révoquer un agent pour un seul utilisateur ?** Retirer le consentement ou la règle `may_act` au STS ; les tokens émis expirent vite, ce qui borne la fenêtre.
5. **Quand un compte de service est-il acceptable ?** Pour les actions de la plateforme elle-même, quand aucun utilisateur n'est en jeu, ou au dernier saut vers un fournisseur qui ne connaît pas l'utilisateur, avec le `sub` conservé dans l'audit.

## Voir aussi

- [Sécurité et autorisation MCP](mcp-authorization.md).
- [Prompt injection et exfiltration](prompt-injection.md).
- [Sécurité et délégation (cas voyage)](../cas-usage-voyage/securite.md)
- [Intégrer un MCP server](../protocoles/integration-mcp-server.md)
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md)
- [A2A](../protocoles/a2a.md)
- [mTLS](./mtls.md)
- [Gouvernance, audit et multi-tenancy des agents](./gouvernance-audit-multitenancy.md)
- [Guardrails et escalade](./guardrails-et-escalade.md)

## Sources

- RFC 8693, *OAuth 2.0 Token Exchange* : <https://www.rfc-editor.org/rfc/rfc8693>
- RFC 8707, *Resource Indicators for OAuth 2.0* : <https://www.rfc-editor.org/rfc/rfc8707>
- RFC 7636, *Proof Key for Code Exchange (PKCE)* : <https://www.rfc-editor.org/rfc/rfc7636>
- RFC 8414, *OAuth 2.0 Authorization Server Metadata* : <https://www.rfc-editor.org/rfc/rfc8414>
- RFC 9068, *JWT Profile for OAuth 2.0 Access Tokens* : <https://www.rfc-editor.org/rfc/rfc9068>
- RFC 9700, *Best Current Practice for OAuth 2.0 Security* : <https://www.rfc-editor.org/rfc/rfc9700>
- RFC 9396, *OAuth 2.0 Rich Authorization Requests* : <https://www.rfc-editor.org/rfc/rfc9396>
- RFC 9449, *OAuth 2.0 Demonstrating Proof of Possession (DPoP)* : <https://www.rfc-editor.org/rfc/rfc9449>
- OAuth 2.1 (draft IETF) : <https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/>
- OpenID Connect CIBA Core 1.0 : <https://openid.net/specs/openid-client-initiated-backchannel-authentication-core-1_0.html>
- SPIFFE, présentation : <https://spiffe.io/docs/latest/spiffe-about/overview/>
- Model Context Protocol, *Authorization* : <https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization>
