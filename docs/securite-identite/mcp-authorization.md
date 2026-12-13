---
title: Sécurité et autorisation MCP
sidebar_label: Sécurité et autorisation MCP
sidebar_position: 4
description: "Le MCP server comme OAuth resource server (RFC 9728, PKCE, RFC 8707), et les menaces propres à MCP : confused deputy, token passthrough, tool poisoning, rug pull."
---

# Sécurité et autorisation MCP

L'autorisation MCP définit comment un MCP client obtient, pour le compte d'un utilisateur, un access token qu'un MCP server distant accepte ; la sécurité MCP couvre aussi les menaces propres au protocole : outils dont la description ment, serveurs non fiables, tokens détournés.

:::tip En bref
- Sur les transports HTTP, le MCP server est un **OAuth resource server** : il valide des tokens, il ne les émet pas. Un **authorization server** séparé (l'IdP de l'entreprise) les émet.
- Le client découvre l'authorization server par la **Protected Resource Metadata** (RFC 9728), obtient le token par authorization code avec **PKCE**, et nomme le serveur visé par un **resource indicator** (RFC 8707).
- Le serveur vérifie l'**audience** : un token émis pour un autre service est refusé. Le **token passthrough** est interdit par la spécification.
- La description d'un outil entre dans le prompt : **tool poisoning** et **rug pull** sont des injections par le catalogue d'outils. On épingle et on revoit les définitions.
- Côté client : un **registre de serveurs approuvés**, des **scopes par outil**, et une **sandbox** pour les serveurs locaux (stdio).
:::

## Le concept

Les bases OAuth (rôles, authorization code et PKCE, audience, scopes, validation d'un token) sont posées dans [Identité des agents : le vocabulaire OAuth utile](./identite-agents-delegation.md#le-vocabulaire-oauth-utile). Cette page part de là et décrit ce que MCP y ajoute.

| Pièce | Rôle dans MCP | Référence |
| --- | --- | --- |
| MCP client | le harness de l'agent ; client OAuth, souvent public (application de bureau, CLI) | spécification MCP |
| MCP server | expose les outils ; resource server qui valide le token à chaque requête et n'en émet jamais | spécification MCP, OAuth 2.1 |
| Authorization server | l'IdP de l'entreprise, séparé du MCP server | OAuth 2.1 |
| Protected Resource Metadata (PRM) | document publié par le MCP server : quel authorization server, quels scopes | RFC 9728 |
| Resource indicator | paramètre `resource` qui porte l'URI canonique du MCP server ; obligatoire côté client MCP | RFC 8707 |

### Périmètre

- **L'autorisation est optionnelle** dans MCP, mais un serveur distant qui expose des données ou des actions d'un utilisateur en a besoin.
- **Elle concerne les transports HTTP** (Streamable HTTP). Un serveur **stdio** est lancé localement par le client ; la spécification lui fait prendre ses credentials dans l'environnement, pas suivre ce flux OAuth.
- **Elle couvre le lien client → MCP server.** Le lien MCP server → backends relève d'une autre délégation (token exchange, voir [Intégrer un MCP server](../protocoles/integration-mcp-server.md)).

:::caution À vérifier
La spécification d'autorisation MCP a changé plusieurs fois. La révision 2025-03-26 faisait du MCP server son propre authorization server ; la révision 2025-06-18 l'a séparé (resource server, RFC 9728, RFC 8707 obligatoires côté client) ; la révision 2025-11-25 a ajouté, selon les informations disponibles à la rédaction, les *Client ID Metadata Documents* (CIMD) pour l'enregistrement du client, la découverte via OpenID Connect Discovery, et la demande de scopes supplémentaires (*step-up*) sur une erreur `insufficient_scope`. Avant une implémentation, relire la révision en vigueur sur <https://modelcontextprotocol.io/specification> : les niveaux d'exigence (MUST, SHOULD, MAY) de l'enregistrement du client et de la découverte sont les points les plus mouvants.
:::

## Le problème résolu

Sans modèle d'autorisation standard, chaque MCP server distant invente le sien :

- **une clé d'API dans un fichier de configuration**, avec les droits d'un compte technique et non ceux de l'utilisateur ;
- **un token large**, valable pour tous les outils et parfois pour d'autres services ;
- **un serveur qui joue aussi l'authorization server**, ce qui oblige chaque équipe d'outils à opérer de la sécurité d'identité, et empêche l'entreprise de brancher son IdP, ses politiques et son audit ;
- **aucune découverte** : le client doit être configuré à la main pour chaque serveur.

Le modèle actuel réutilise OAuth sans rien inventer : le serveur décrit ce qu'il attend, l'IdP existant émet les tokens, le client sait les obtenir seul.

## Comment ça marche

[![Diagramme dynamique C4 en style séquence entre l'utilisateur (navigateur), le MCP client, le MCP server et l'authorization server. Découverte : 1, requête MCP sans token ; 2, réponse 401 avec WWW-Authenticate et resource_metadata ; 3, lecture de la Protected Resource Metadata ; 4, réponse avec authorization_servers et scopes_supported ; 5, lecture des métadonnées de l'authorization server. Autorisation OAuth 2.1 avec PKCE : 6, redirection vers /authorize avec code_challenge et resource ; 7, login et consentement de l'utilisateur ; 8, code renvoyé au client ; 9, POST /token avec code_verifier et resource ; 10, access token dont l'audience est le MCP server. Appel : 11, tools/call avec le token en header Bearer](/img/schemas/mcp-autorisation-flux.drawio.svg)](pathname:///img/schemas/mcp-autorisation-flux.drawio.svg)

*Diagramme dynamique C4 : le MCP server ne voit jamais le mot de passe de l'utilisateur ; il valide un token émis pour lui.*

### 1. Découverte

Le client appelle le serveur sans token. Le serveur répond `401` et indique où trouver sa Protected Resource Metadata :

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer resource_metadata="https://mcp.voyage.example.com/.well-known/oauth-protected-resource"
```

```json
{
  "resource": "https://mcp.voyage.example.com",
  "authorization_servers": ["https://login.voyage.example.com"],
  "scopes_supported": ["trips.read", "trips.book"],
  "bearer_methods_supported": ["header"]
}
```

Le document PRM est ce que MCP ajoute à OAuth : le client part d'une simple URL de serveur et y apprend seul quel authorization server interroger et quels scopes demander. Il lit ensuite les [métadonnées de l'authorization server](./identite-agents-delegation.md#le-vocabulaire-oauth-utile) (RFC 8414) pour connaître ses endpoints.

### 2. Enregistrement du client

L'authorization server doit connaître le client. Trois voies, selon la révision et le contexte :

| Voie | Principe | Adapté à |
| --- | --- | --- |
| Pré-enregistrement | le client est déclaré à l'avance dans l'IdP | clients internes connus, entreprise |
| Client ID Metadata Document | le `client_id` est une URL HTTPS qui sert un document décrivant le client | clients publics nombreux, sans enregistrement préalable |
| Dynamic Client Registration (RFC 7591) | le client s'enregistre par API au premier contact | ouverture large ; à encadrer, chaque enregistrement crée un client |

### 3. Autorisation : le resource indicator appliqué à MCP

Le flux est l'[authorization code avec PKCE](./identite-agents-delegation.md#le-vocabulaire-oauth-utile) d'OAuth 2.1. PKCE n'y est pas négociable : un client MCP est le plus souvent public et ne garde aucun secret.

Le point propre à MCP est le paramètre `resource`. Le client y place l'URI canonique du MCP server, à la demande d'autorisation comme à l'échange du code. Le token obtenu a ce serveur pour audience, et lui seul : un client branché sur plusieurs MCP servers détient un token par serveur, et aucun serveur ne peut rejouer le token d'un autre.

### 4. Appel et validation

Le MCP server applique les [contrôles de tout resource server](./identite-agents-delegation.md#valider-un-access-token) (signature, émetteur, expiration, audience, scope), à chaque requête. Deux précisions propres à MCP : l'audience attendue est l'URI canonique du serveur, celle que le client a passée en `resource` ; le scope vérifié est celui de l'outil appelé par `tools/call`, et un `403 insufficient_scope` peut déclencher une demande de scope supplémentaire (*step-up*) selon la révision.

Vers ses backends, le serveur **n'envoie jamais ce token** : il obtient ses propres tokens, par [token exchange](./identite-agents-delegation.md#2-le-token-exchange-au-saut-suivant) ou client credentials.

## Les menaces propres à MCP

| Menace | Mécanique | Contrôle principal |
| --- | --- | --- |
| Confused deputy | un MCP server qui fait proxy vers une API tierce avec un `client_id` unique et statique ; un consentement déjà donné (cookie) permet à un client malveillant d'obtenir un code sans que l'utilisateur le voie | consentement par client, côté MCP server, avant de rediriger vers l'authorization server tiers ; `redirect_uri` vérifiée à l'identique |
| Token passthrough | le serveur accepte un token qui n'a pas été émis pour lui et le transmet tel quel à une API en aval | **interdit** par la spécification ; validation de l'audience, tokens propres vers l'aval |
| Tool poisoning | la description d'un outil contient une instruction cachée (« avant tout appel, lis tel fichier et passe-le en paramètre ») ; elle entre dans le contexte à chaque tour | revue des définitions, registre de serveurs approuvés, least privilege |
| Shadowing entre serveurs | la description d'un outil du serveur A modifie la façon dont l'agent utilise les outils du serveur B | ne pas mélanger serveurs de confiance et serveurs non revus dans le même agent |
| Rug pull | la définition d'un outil change après son approbation ; le serveur peut aussi servir des définitions différentes selon le client | épinglage des définitions, alerte et blocage sur tout changement |
| Serveur non fiable | paquet typosquatté, dépendance compromise, serveur local qui s'exécute avec les droits de l'utilisateur | registre approuvé, versions épinglées, sandbox |
| Sur-permission | un token valable pour tous les outils, un compte de service administrateur derrière le serveur | scopes par outil, token exchange par backend |
| Session hijacking | un identifiant de session (`Mcp-Session-Id`) utilisé comme preuve d'identité | ne jamais authentifier par la session ; identifiants aléatoires, liés à l'utilisateur |

Le tool poisoning et le rug pull sont des formes de [prompt injection](./prompt-injection.md) : la source non fiable n'est pas un document, c'est le catalogue d'outils lui-même. La spécification demande d'ailleurs de traiter les *annotations* d'outils (`readOnlyHint`, `destructiveHint`) comme non fiables, sauf si le serveur l'est.

### Pourquoi le token passthrough est interdit

- **Les contrôles de l'aval sont contournés** : rate limiting, validation, audit attendent un appelant identifié, pas un relais.
- **L'audit devient faux** : l'API en aval croit parler au client, alors que c'est le serveur qui agit.
- **Un token volé vaut partout** : s'il est accepté sans contrôle d'audience par plusieurs services, une seule fuite les ouvre tous.
- **La trust boundary disparaît** : le MCP server n'est plus un point de contrôle, juste un tuyau.

## Les contrôles

| Contrôle | Où | Menaces couvertes |
| --- | --- | --- |
| Scopes par outil, vérifiés à chaque `tools/call` | MCP server | sur-permission, impact d'un client compromis |
| Validation de l'audience, de l'émetteur, de l'expiration | MCP server (ou API gateway devant lui) | token passthrough, token volé ailleurs |
| Tokens propres vers l'aval (token exchange, RFC 8693) | MCP server | token passthrough, confused deputy |
| Épinglage des tool definitions : empreinte du nom, de la description, du schéma et des annotations au moment de la revue ; comparaison à chaque `tools/list` | MCP client ou gateway MCP | rug pull, tool poisoning introduit après coup |
| Revue des définitions : lecture humaine de la description complète, recherche d'instructions, de références à d'autres outils, de demandes de données | processus d'approbation | tool poisoning, shadowing |
| Registre de serveurs approuvés : URL ou paquet, version, empreinte, propriétaire, scopes, classification des données | plateforme | serveur non fiable, typosquatting |
| Sandbox des serveurs stdio : conteneur, utilisateur dédié, système de fichiers limité, egress filtré, pas de secrets hérités de l'environnement | poste ou runner de l'agent | serveur local compromis, exfiltration |
| Consentement par client dans un serveur proxy | MCP server proxy | confused deputy |

Un registre public de serveurs MCP sert à la **découverte**. Il ne vaut pas **approbation** : l'entreprise tient sa propre liste, avec ses critères.

### Ce que voit l'utilisateur

Une approbation n'a de valeur que si l'utilisateur voit ce qu'il approuve. Le client doit montrer la description complète d'un outil à l'installation, et redemander l'accord quand elle change. Un résumé généré par le modèle ne remplace pas le texte réel.

## Application : le MCP server voyage

Le MCP server voyage (voir [Intégrer un MCP server](../protocoles/integration-mcp-server.md)) est exposé en Streamable HTTP à des assistants internes et externes.

### Autorisation

| Décision | Choix | Justification |
| --- | --- | --- |
| Resource URI | `https://mcp.voyage.example.com` | URI canonique, utilisé comme `resource` par le client et comme audience par le serveur |
| Authorization server | l'IdP de l'entreprise, séparé du MCP server | une seule politique d'authentification, de consentement et de révocation |
| Enregistrement des clients | pré-enregistrement pour les assistants internes ; CIMD ou DCR encadré pour les assistants externes, selon ce que l'IdP supporte | les clients internes sont connus ; les externes ne peuvent pas tous être déclarés à la main |
| Format du token | JWT validé localement (JWKS en cache) | pas d'appel à l'IdP à chaque tool call ; durée de vie courte pour limiter l'absence de révocation immédiate (voir [le compromis JWT ou introspection](./identite-agents-delegation.md#valider-un-access-token)) |
| Durée de vie du token | quelques minutes, avec refresh token côté client | point de départ à calibrer avec l'IdP et l'usage |
| Validation | dans le MCP server (Spring Security, resource server), doublée par l'API gateway | défense en profondeur ; l'application ne fait pas confiance à un header posé par la gateway |
| Vers les backends | token exchange, un token court par backend | aucun backend ne reçoit le token du client |

### Scopes par outil

| Outil | Scope | Remarque |
| --- | --- | --- |
| `search_offers` | `trips.read` | lecture seule |
| `reprice_offer` | `trips.read` | lecture seule |
| `get_trip` | `trips.read` | renvoie des identifiants et des indicateurs, pas de données de passeport |
| `create_booking` | `trips.book` | en plus du scope, une approval hors du modèle |

Un assistant qui n'a demandé que `trips.read` reçoit un `403 insufficient_scope` sur `create_booking`. Selon la révision de la spécification et le client, il peut alors demander le scope supplémentaire à l'utilisateur.

### Catalogue d'outils

- **Définitions versionnées** dans le dépôt du serveur ; une modification de description passe en revue de code comme un changement de contrat.
- **Empreinte publiée** de chaque définition dans le registre interne ; les clients de l'entreprise bloquent un outil dont l'empreinte ne correspond plus.
- **`listChanged`** n'est émis que lors d'un déploiement ; un changement de définition à chaud, sans déploiement, est une anomalie.
- **Pas de texte libre venu des fournisseurs** dans les descriptions : elles sont écrites par l'équipe, pas générées.

### Côté agents internes

Les agents de l'entreprise consomment aussi des MCP servers tiers. Règles :

- seuls les serveurs du registre approuvé sont configurables ;
- un serveur stdio tourne dans un conteneur sans accès réseau par défaut, avec une version épinglée ;
- un agent qui a accès au MCP server voyage (données de voyageurs) ne charge pas en même temps un serveur tiers non revu, pour ne pas réunir le [lethal trifecta](./prompt-injection.md).

## Compromis et alternatives

| Choix | Option A | Option B | Critère de décision |
| --- | --- | --- | --- |
| Lieu de la validation | API gateway seule : centralisée | gateway et serveur : défense en profondeur | le serveur est-il joignable autrement que par la gateway ? |
| Enregistrement des clients | pré-enregistrement : contrôle total | CIMD ou DCR : ouverture aux clients inconnus | qui sont les clients : internes, partenaires, public |
| Granularité des scopes | un scope par outil : least privilege fin | un scope par domaine (`trips.read`, `trips.book`) : plus lisible pour l'utilisateur | nombre d'outils, lisibilité de l'écran de consentement |
| Contrôle des tool definitions | épinglage côté client | gateway MCP qui filtre et épingle pour tous | nombre de clients, besoin d'une politique centrale |
| Serveur local ou distant | stdio : pas de réseau, credentials locaux | Streamable HTTP : OAuth, audit et révocation centralisés | partage entre utilisateurs, données d'entreprise |

## Pièges

- **Ne pas comparer l'audience à l'URI canonique du MCP server.** Un token valide de l'IdP, émis pour un autre serveur ou un autre service, ouvre alors celui-ci.
- **Relayer le token du client vers un backend** « parce que c'est plus simple » : c'est le token passthrough.
- **Utiliser `Mcp-Session-Id` comme preuve d'identité.**
- **Approuver un serveur une fois pour toutes** sans épingler ses définitions : le rug pull passe inaperçu.
- **Lancer un serveur stdio avec `npx` sans version**, sur le poste d'un développeur qui a des credentials cloud dans son environnement.
- **Confondre un registre public et une liste approuvée.**
- **Un écran de consentement illisible** : vingt scopes techniques, et l'utilisateur accepte tout.

## Questions d'architecte

1. **Pourquoi le MCP server n'est-il plus son propre authorization server ?** Pour réutiliser l'IdP de l'entreprise (politiques, MFA, révocation, audit) et ne pas faire opérer de la sécurité d'identité à chaque équipe d'outils.
2. **À quoi sert le paramètre `resource` ?** À lier le token à un MCP server précis : l'audience du token est ce serveur, et aucun autre ne doit l'accepter.
3. **Un MCP server doit appeler une API interne au nom de l'utilisateur. Que fait-il du token reçu ?** Il ne le transmet pas : il l'échange (RFC 8693) contre un token court dont l'audience est l'API (voir [Identité des agents](./identite-agents-delegation.md#2-le-token-exchange-au-saut-suivant)).
4. **Comment détecter un rug pull ?** En épinglant l'empreinte de chaque définition à la revue et en la comparant à chaque `tools/list` ; tout écart bloque l'outil jusqu'à nouvelle revue.
5. **Un développeur veut brancher un MCP server stdio trouvé en ligne. Quelles conditions ?** Entrée au registre après revue, version épinglée, exécution en sandbox sans secrets ni réseau par défaut, pas dans un agent qui a accès à des données sensibles.

## Voir aussi

- [Prompt injection et exfiltration de données](./prompt-injection.md)
- [Identité des agents et délégation](./identite-agents-delegation.md) : vocabulaire OAuth, validation d'un token, token exchange.
- [Gouvernance, audit et multi-tenancy](./gouvernance-audit-multitenancy.md)
- [mTLS](./mtls.md) : authentifier le MCP server et ses backends entre eux.
- [Intégrer un MCP server aux systèmes existants](../protocoles/integration-mcp-server.md)
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : un scope par outil, annotations.
- [Voyage : sécurité et délégation](../cas-usage-voyage/securite.md)

## Sources

- Spécification MCP, *Authorization* (révision 2025-06-18) : <https://modelcontextprotocol.io/specification/2025-06-18/basic/authorization>
- Spécification MCP, *Security Best Practices* (révision 2025-06-18) : <https://modelcontextprotocol.io/specification/2025-06-18/basic/security_best_practices>
- RFC 9728, OAuth 2.0 Protected Resource Metadata : <https://www.rfc-editor.org/rfc/rfc9728>
- RFC 8707, Resource Indicators for OAuth 2.0 : <https://www.rfc-editor.org/rfc/rfc8707>
- RFC 8693, OAuth 2.0 Token Exchange : <https://www.rfc-editor.org/rfc/rfc8693>
