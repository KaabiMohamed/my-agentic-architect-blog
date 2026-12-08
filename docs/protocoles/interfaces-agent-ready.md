---
title: Interfaces agent-ready
sidebar_label: Interfaces agent-ready
sidebar_position: 1
description: "Concevoir des tool contracts qu'un agent peut utiliser sans risque, avec deux exemples complets : réserver un vol et passer commande en e-commerce."
---

# Interfaces agent-ready

Une interface agent-ready est une API exposée sous forme d'outils qu'un agent peut découvrir, comprendre et appeler sans risque : le contrat guide le modèle et se défend contre ses erreurs.

:::tip En bref
- Un outil expose une **capacité métier**, pas un miroir d'endpoint ; le routage entre API reste côté serveur.
- La **description est un prompt** : quand utiliser l'outil, quand ne pas l'utiliser, préconditions, effets de bord.
- Le **schéma est strict** et validé côté serveur ; les **erreurs sont actionnables** (`code`, `retryable`, `hint`).
- Toute écriture porte une **idempotency key** ; après un timeout, on rappelle avec la même clé.
- L'irréversible exige une **approval hors du modèle** : le garde-fou est dans le code, pas dans le prompt.
:::

## API classique ou interface agent-ready

Une API pensée pour un développeur suppose un lecteur attentif qui code une fois pour toutes. Un agent lit la description de l'outil au moment d'agir, choisit parmi tous les outils disponibles et produit lui-même les arguments : il peut se tromper d'outil, d'argument ou d'ordre d'appel.

MCP standardise la découverte et l'appel des outils (`tools/list`, `tools/call`) ; il ne dit rien de la qualité du contrat. C'est le rôle de l'architecte. Voir [A2A](a2a.md) pour la délégation d'une mission entière à un autre agent.

## Les dix règles d'un tool contract

| # | Règle | Pourquoi |
|---|---|---|
| 1 | **Une capacité métier, pas un miroir d'endpoint** : `search_offers`, pas `GET /v2/flights?...` | Moins d'outils et moins d'enchaînements, donc moins d'erreurs. |
| 2 | **La description est un prompt** : quand l'utiliser, quand ne pas l'utiliser, préconditions, effets de bord | C'est le seul texte que le modèle lit pour choisir l'outil. |
| 3 | **Input schema strict** : types, `enum`, formats, `required`, `additionalProperties: false`, validation serveur | Les arguments produits par le modèle ne sont jamais fiables par défaut. |
| 4 | **Sortie structurée et compacte** : ids stables, `expiresAt`, pas de payload brut | Chaque champ coûte des tokens ; l'agent doit pouvoir enchaîner l'appel suivant. |
| 5 | **Erreurs actionnables** : `code`, `retryable`, `hint` qui dit quoi faire ensuite | Sinon le modèle réessaie à l'aveugle ou invente une réponse. |
| 6 | **Effets de bord déclarés** : annotations MCP `readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint` | Le harness peut décider quoi auto-approuver. |
| 7 | **Idempotency key sur toute écriture** | Un retry après un timeout ne doit jamais exécuter deux fois. |
| 8 | **Un scope OAuth par outil** : `trips.read`, `trips.book` | Least privilege, outil par outil. |
| 9 | **Approval hors du modèle pour l'irréversible** | Le modèle ne peut pas fabriquer un accord qu'il n'a pas reçu. |
| 10 | **Contrat versionné et léger** : `tools/list`, notification `listChanged`, taille surveillée | Un catalogue d'outils trop gros dépasse les limites de certains clients. |

:::caution Taille du contrat
Exemple observé : la liste d'outils MCP de Brin pesait 113 Ko, au-delà d'une limite d'environ 100 Ko rapportée par des développeurs pour ChatGPT. Cette limite n'est pas confirmée par OpenAI. Voir [Agent ou workflow](../fondamentaux/agent-ou-workflow.md).
:::

## Exemple : trois outils pour réserver un vol (voyage)

[![Séquence en six étapes : search_offers et reprice_offer en lecture seule, puis create_booking avec une idempotency key K qui renvoie PENDING_APPROVAL, une approval du voyageur hors du modèle, et un second create_booking avec la même clé K qui renvoie CONFIRMED et le PNR](/img/schemas/interfaces-booking.drawio.svg)](pathname:///img/schemas/interfaces-booking.drawio.svg)

*Deux lectures, une écriture en deux temps : l'approval passe par le voyageur, jamais par le modèle.*

### `search_offers` : lecture seule

```json
{
  "name": "search_offers",
  "description": "Cherche des offres de vol réservables. À utiliser quand le voyageur donne au moins une origine, une destination et une date. Ne réserve rien. Les offres expirent : rappeler reprice_offer avant toute réservation.",
  "inputSchema": {
    "type": "object",
    "required": ["origin", "destination", "departureDate", "passengers"],
    "additionalProperties": false,
    "properties": {
      "origin":        { "type": "string", "pattern": "^[A-Z]{3}$", "description": "Code IATA, ex. CDG" },
      "destination":   { "type": "string", "pattern": "^[A-Z]{3}$" },
      "departureDate": { "type": "string", "format": "date" },
      "returnDate":    { "type": "string", "format": "date" },
      "passengers":    { "type": "integer", "minimum": 1, "maximum": 9 },
      "cabin":         { "type": "string", "enum": ["economy", "premium", "business", "first"], "default": "economy" },
      "maxResults":    { "type": "integer", "minimum": 1, "maximum": 10, "default": 5 }
    }
  },
  "annotations": { "readOnlyHint": true, "idempotentHint": true, "openWorldHint": true }
}
```

- **Sortie** : 5 offres au plus, chacune avec `offerId`, prix total, segments, `fareFamily`, `expiresAt`.
- **Erreurs** : `INVALID_AIRPORT` (non retryable, hint : demander le code au voyageur), `NO_AVAILABILITY` (non retryable, hint : proposer d'autres dates), `UPSTREAM_TIMEOUT` (retryable une fois).
- **Exécution** : scope `trips.read`, timeout 8 s, cache de 60 s par requête identique pour tenir le look-to-book, quota par voyageur et par agent.

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| Un outil `search_offers`, pas un outil par API fournisseur | L'agent raisonne en intentions. Le choix de l'API (agrégateur, NDC) et le routage restent côté serveur, là où vivent les règles. |
| `origin` et `destination` en code IATA, avec un `pattern` | « Paris » désigne plusieurs aéroports. Un format strict force le modèle à demander au voyageur plutôt qu'à deviner. |
| `passengers` borné de 1 à 9 | Valeurs fermées : un argument aberrant est rejeté par le schéma avant d'atteindre le backend. |
| `cabin` en `enum`, avec une valeur par défaut | Le modèle ne peut pas inventer une classe de voyage ; le défaut évite un aller-retour inutile. |
| `maxResults` plafonné à 10, défaut 5 | Chaque offre coûte des tokens ; le voyageur ne compare pas cinquante options. |
| `additionalProperties: false` | Un argument inventé est rejeté avec une erreur, au lieu d'être ignoré en silence. |
| La description dit « ne réserve rien » et « rappeler reprice_offer » | Elle décrit l'enchaînement attendu : c'est la seule documentation que le modèle lit. |
| `readOnlyHint` et `idempotentHint` | Le harness peut l'appeler sans approval et le retenter sans risque. |
| `openWorldHint: true` | L'outil interroge des systèmes externes : le résultat n'est ni garanti ni stable. |
| Scope `trips.read` | Un assistant peut chercher sans avoir le droit de réserver. |
| Cache de 60 s et quotas | Tenir le look-to-book : chaque recherche a un coût chez le fournisseur. |
| Timeout de 8 s | Une recherche multi-fournisseurs est lente ; au-delà, une erreur explicite vaut mieux qu'une attente. Valeur à calibrer. |

### `reprice_offer` : lecture seule

Un prix qui change n'est pas une erreur : c'est un résultat normal, qui impose de redemander l'accord du voyageur. Il sort dans un `status`.

```json
{
  "name": "reprice_offer",
  "description": "Revalide le prix et la disponibilité d'une offre juste avant une réservation. À appeler après search_offers et avant create_booking. Si le statut est PRICE_CHANGED, présenter le nouveau prix au voyageur avant d'aller plus loin. Ne réserve rien.",
  "inputSchema": {
    "type": "object",
    "required": ["offerId"],
    "additionalProperties": false,
    "properties": { "offerId": { "type": "string" } }
  },
  "annotations": { "readOnlyHint": true, "idempotentHint": true, "openWorldHint": true }
}
```

- **Sortie** : `status` (`CONFIRMED`, `PRICE_CHANGED` ou `EXPIRED`), `price`, `previousPrice`, `expiresAt`, et un nouvel `offerId` si le fournisseur en émet un.
- **Erreurs** : `OFFER_NOT_FOUND` (non retryable, hint : relancer `search_offers`), `UPSTREAM_TIMEOUT` (retryable une fois).
- **Exécution** : scope `trips.read`, timeout 5 s.

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| Un outil dédié, séparé de la réservation | L'offre expire : on vérifie juste avant d'écrire, et le voyageur voit le prix qu'il va payer. |
| `PRICE_CHANGED` est un `status`, pas une erreur | C'est un résultat métier normal. Une erreur pousserait le modèle à réessayer ; un statut l'amène à consulter le voyageur. |
| Un seul paramètre, `offerId` | Le serveur connaît déjà le détail de l'offre : moins d'arguments, moins d'erreurs possibles. |
| `previousPrice` dans la sortie | L'agent peut expliquer l'écart au voyageur. |
| Un nouvel `offerId` possible | Certains fournisseurs réémettent l'offre lors de la revalidation : c'est ce nouvel identifiant qu'il faut réserver. |
| `readOnlyHint` malgré l'appel au fournisseur | Aucun effet de bord pour le voyageur, donc pas d'approval. |
| Timeout de 5 s | Appel unitaire, plus court qu'une recherche. Valeur à calibrer. |

### `create_booking` : écriture irréversible

L'idempotency key identifie l'**intention de réserver**, pas l'appel. Le même outil demande l'approval puis finalise :

1. Premier appel avec la clé K : rien n'est réservé. La plateforme envoie une demande d'approval au voyageur (push, CIBA) et répond `PENDING_APPROVAL`.
2. Le voyageur approuve dans l'app, hors de la conversation.
3. Second appel avec **la même clé K** : la plateforme réserve et répond `CONFIRMED` avec le PNR, ou `IN_PROGRESS` si la réservation dépasse le timeout de l'outil.

```json
{
  "name": "create_booking",
  "description": "Réserve une offre revalidée, au nom du voyageur. Exige l'approval explicite du voyageur, obtenue hors de la conversation : le premier appel renvoie PENDING_APPROVAL, rappeler ensuite avec la même idempotencyKey. Si la réponse est IN_PROGRESS, rappeler plus tard avec la même clé. Ne jamais générer une nouvelle clé pour réessayer.",
  "inputSchema": {
    "type": "object",
    "required": ["offerId", "expectedPrice", "passengerIds", "paymentMethodId", "idempotencyKey"],
    "additionalProperties": false,
    "properties": {
      "offerId":         { "type": "string" },
      "expectedPrice":   { "type": "object", "required": ["amount", "currency"],
                           "properties": { "amount": { "type": "number" }, "currency": { "type": "string", "pattern": "^[A-Z]{3}$" } } },
      "passengerIds":    { "type": "array", "items": { "type": "string" }, "minItems": 1, "maxItems": 9 },
      "paymentMethodId": { "type": "string", "description": "Moyen de paiement tokenisé du profil, jamais un numéro de carte" },
      "idempotencyKey":  { "type": "string", "format": "uuid" }
    }
  },
  "annotations": { "readOnlyHint": false, "destructiveHint": true, "idempotentHint": true, "openWorldHint": true }
}
```

Choix de conception :

- **`expectedPrice`** : si le prix réel diffère, la plateforme refuse (`PRICE_CHANGED`) au lieu de débiter un autre montant.
- **`passengerIds`, `paymentMethodId`** : des références, jamais de données personnelles ni de numéro de carte dans le prompt.
- **`destructiveHint: true`** : réserver ne détruit rien mais engage de l'argent ; le harness ne doit jamais l'auto-approuver.

| Erreur | Retryable | Hint pour le modèle |
|---|---|---|
| `PRICE_CHANGED` | non | relancer `reprice_offer`, redemander l'accord du voyageur |
| `OFFER_EXPIRED` | non | relancer `search_offers` |
| `APPROVAL_DENIED`, `APPROVAL_EXPIRED` | non | s'arrêter et informer le voyageur |
| `PAYMENT_DECLINED` | non | proposer un autre moyen de paiement |
| `IDEMPOTENCY_CONFLICT` | non | même clé, autre payload : bug côté agent |
| `UPSTREAM_TIMEOUT` | oui, **même clé** | rappeler : le résultat est peut-être déjà acquis |

**Exécution** : scope `trips.book`, timeout 30 s, une approval par clé, trace corrélée de bout en bout (même identifiant de l'agent au système de réservation).

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| L'idempotency key représente l'intention de réserver | Elle relie les deux appels (approval puis réservation) et survit à tous les retries. |
| Une clé générée une seule fois par l'agent, au moment de l'intention | Si l'agent en génère une nouvelle à chaque retry, la protection disparaît. Le serveur refuse une clé réutilisée avec un autre payload (`IDEMPOTENCY_CONFLICT`). |
| `expectedPrice` obligatoire | Contrat de prix : la plateforme ne débite jamais un autre montant que celui approuvé. |
| `passengerIds` et `paymentMethodId` sont des références | Pas de données personnelles ni de numéro de carte dans le contexte du modèle ni dans ses logs. Le paiement reste hors du périmètre de l'agent. |
| Deux appels, avec `PENDING_APPROVAL` entre les deux | L'approval naît hors du modèle. Il n'existe pas d'outil « approuver » que le modèle pourrait appeler lui-même. |
| `destructiveHint: true` | Réserver engage de l'argent : le harness ne doit jamais auto-approuver cet appel. |
| `idempotentHint: true` | Grâce à la clé, rappeler l'outil est sans danger : c'est ce qui permet le retry après un timeout. |
| Scope `trips.book`, séparé de `trips.read` | Le droit de réserver se donne à part, outil par outil. |
| Timeout de 30 s et statut `IN_PROGRESS` | Une réservation enchaîne plusieurs systèmes. Au-delà du timeout, l'outil rend la main avec un état explicite, et l'agent rappelle avec la même clé. |
| Toutes les erreurs non retryable, sauf le timeout | Seul le timeout laisse le résultat incertain. Les autres erreurs demandent une décision du voyageur, pas un retry. |

## Exemple : trois outils pour passer commande (e-commerce)

[![Séquence en six étapes : search_products et set_cart_item, réversibles, puis place_order avec la version du panier, le total attendu et une idempotency key K qui renvoie PENDING_APPROVAL, une approval du client hors du modèle, et un second place_order avec la même clé K qui renvoie CONFIRMED et l'orderId](/img/schemas/interfaces-checkout.drawio.svg)](pathname:///img/schemas/interfaces-checkout.drawio.svg)

*Même structure que le voyage : la recherche et le panier sont réversibles, la commande passe par une approval du client.*

### `search_products` : lecture seule

```json
{
  "name": "search_products",
  "description": "Cherche des produits disponibles dans le catalogue. À utiliser pour répondre à une demande d'achat ou comparer des articles. Ne modifie ni le panier ni une commande. Renvoie des variantId (taille, couleur) à passer à set_cart_item.",
  "inputSchema": {
    "type": "object",
    "required": ["query"],
    "additionalProperties": false,
    "properties": {
      "query":      { "type": "string", "minLength": 2, "maxLength": 200 },
      "category":   { "type": "string" },
      "size":       { "type": "string" },
      "maxPrice":   { "type": "number", "minimum": 0 },
      "inStockOnly":{ "type": "boolean", "default": true },
      "sort":       { "type": "string", "enum": ["relevance", "price_asc", "price_desc", "rating"], "default": "relevance" },
      "maxResults": { "type": "integer", "minimum": 1, "maximum": 10, "default": 5 }
    }
  },
  "annotations": { "readOnlyHint": true, "idempotentHint": true, "openWorldHint": false }
}
```

- **Sortie** : 5 produits au plus, chacun avec `productId`, ses `variantId` (taille, couleur), prix, stock et délai de livraison estimé.
- **Erreurs** : `NO_RESULTS` (non retryable, hint : élargir la recherche ou demander une précision), `INVALID_FILTER` (non retryable, hint : corriger la catégorie ou la taille).
- **Exécution** : scope `catalog.read`, timeout 3 s, cache court par requête identique.

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| `query` en texte libre, filtres optionnels | Le client s'exprime en langage naturel ; les filtres structurés affinent sans rien imposer. |
| Des `variantId` dans la sortie | Le panier se remplit avec une variante (taille, couleur), pas avec un produit : l'agent a directement l'identifiant de l'appel suivant. |
| `inStockOnly` par défaut | Proposer un article indisponible fait perdre un tour de conversation. |
| `sort` en `enum` | Valeurs fermées : le modèle ne peut pas inventer un tri. |
| `openWorldHint: false` | Le catalogue est un système interne et maîtrisé, contrairement aux fournisseurs du voyage. |
| Scope `catalog.read`, timeout 3 s | Lecture rapide, sur un index interne. Valeur à calibrer. |

### `set_cart_item` : écriture réversible

La décision clé : une **quantité absolue** plutôt qu'un ajout. `set_cart_item(variantId, 1)` appelé deux fois donne le même panier ; `add_to_cart` appelé deux fois après un timeout mettrait deux articles. L'outil est idempotent par construction, sans idempotency key. `quantity: 0` retire l'article.

```json
{
  "name": "set_cart_item",
  "description": "Fixe la quantité d'une variante dans le panier du client (0 pour la retirer). Ne passe pas commande. Renvoie le panier complet et sa cartVersion, à présenter au client avant place_order.",
  "inputSchema": {
    "type": "object",
    "required": ["variantId", "quantity"],
    "additionalProperties": false,
    "properties": {
      "variantId": { "type": "string" },
      "quantity":  { "type": "integer", "minimum": 0, "maximum": 10 }
    }
  },
  "annotations": { "readOnlyHint": false, "destructiveHint": false, "idempotentHint": true, "openWorldHint": false }
}
```

- **Sortie** : le panier complet, `cartVersion`, total, frais de livraison et alertes (prix modifié, stock faible).
- **Erreurs** : `OUT_OF_STOCK` (non retryable, hint : proposer une autre taille ou un produit proche), `QUANTITY_LIMIT` (non retryable, hint : réduire la quantité).
- **Exécution** : scope `cart.write`, timeout 3 s, retry autorisé puisque l'outil est idempotent, auto-approval possible par le harness (rien n'est engagé).

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| Quantité absolue (`set`), pas un ajout (`add`) | Idempotent par construction : un retry après un timeout ne double pas l'article. Pas besoin d'idempotency key. |
| `quantity: 0` pour retirer | Un seul outil pour ajouter, modifier et retirer : moins d'outils à choisir pour le modèle. |
| Plafond de 10 par ligne | Limite métier qui bloque une quantité aberrante produite par le modèle. |
| Le panier complet et `cartVersion` dans la sortie | L'agent montre au client exactement ce qui sera commandé, et garde la version à passer à `place_order`. |
| `destructiveHint: false`, auto-approval possible | Rien n'est engagé : le client peut tout modifier jusqu'à la commande. Demander une approval à chaque ligne de panier serait de la friction inutile. |
| Scope `cart.write`, séparé de `orders.place` | Un assistant peut préparer un panier sans pouvoir commander. |

### `place_order` : écriture irréversible

La décision clé : la commande porte la **`cartVersion` que le client a vue**. Si le panier a changé depuis (stock, prix, autre appareil), la plateforme refuse avec `CART_CHANGED`. Le client approuve ainsi toujours exactement ce qui sera commandé. Le reste suit le même schéma que `create_booking` : premier appel en `PENDING_APPROVAL`, approval hors du modèle, second appel avec la même idempotency key.

```json
{
  "name": "place_order",
  "description": "Passe commande du panier du client. Exige l'approval explicite du client, obtenue hors de la conversation : le premier appel renvoie PENDING_APPROVAL, rappeler ensuite avec la même idempotencyKey. Si la réponse est IN_PROGRESS, rappeler plus tard avec la même clé. Ne jamais générer une nouvelle clé pour réessayer.",
  "inputSchema": {
    "type": "object",
    "required": ["cartVersion", "expectedTotal", "shippingAddressId", "paymentMethodId", "idempotencyKey"],
    "additionalProperties": false,
    "properties": {
      "cartVersion":       { "type": "integer", "minimum": 1 },
      "expectedTotal":     { "type": "object", "required": ["amount", "currency"],
                             "properties": { "amount": { "type": "number" }, "currency": { "type": "string", "pattern": "^[A-Z]{3}$" } } },
      "shippingAddressId": { "type": "string", "description": "Adresse du profil client, jamais une adresse saisie dans le prompt" },
      "paymentMethodId":   { "type": "string", "description": "Moyen de paiement tokenisé, jamais un numéro de carte" },
      "idempotencyKey":    { "type": "string", "format": "uuid" }
    }
  },
  "annotations": { "readOnlyHint": false, "destructiveHint": true, "idempotentHint": true, "openWorldHint": true }
}
```

| Erreur | Retryable | Hint pour le modèle |
|---|---|---|
| `CART_CHANGED` | non | relire le panier, le présenter à nouveau au client |
| `PRICE_CHANGED` | non | présenter le nouveau total, redemander l'accord |
| `OUT_OF_STOCK` | non | retirer ou remplacer l'article, puis représenter le panier |
| `ADDRESS_UNDELIVERABLE` | non | demander au client une autre adresse de son profil |
| `APPROVAL_DENIED`, `APPROVAL_EXPIRED` | non | s'arrêter et informer le client |
| `PAYMENT_DECLINED` | non | proposer un autre moyen de paiement |
| `IDEMPOTENCY_CONFLICT` | non | même clé, autre payload : bug côté agent |
| `UPSTREAM_TIMEOUT` | oui, **même clé** | rappeler : la commande est peut-être déjà passée |

**Exécution** : scope `orders.place`, timeout 30 s, jamais d'auto-approval, trace corrélée du panier jusqu'au paiement.

#### Pourquoi ces choix

| Choix | Pourquoi |
|---|---|
| `cartVersion` obligatoire | Verrou optimiste : si le panier a changé depuis que le client l'a vu, la commande est refusée (`CART_CHANGED`). Le client approuve toujours ce qui sera commandé. |
| Pas de liste d'articles dans les arguments | La source de vérité est le panier côté serveur ; le modèle ne peut pas glisser un article qui n'y est pas. |
| `expectedTotal` | Même rôle que `expectedPrice` : jamais de débit d'un autre montant que celui approuvé. |
| `shippingAddressId` et `paymentMethodId` sont des références | Pas d'adresse ni de numéro de carte dans le contexte du modèle ; une adresse saisie dans le prompt pourrait venir d'une prompt injection. |
| Deux appels, avec `PENDING_APPROVAL` entre les deux | Même raison que pour le voyage : l'approval naît hors du modèle. |
| `destructiveHint: true`, timeout de 30 s, statut `IN_PROGRESS` | La commande engage de l'argent et enchaîne stock, paiement et OMS : jamais d'auto-approval, et un état explicite si le traitement dépasse le timeout. |
| Scope `orders.place` | Le droit de commander se donne à part. |

## Voyage et e-commerce : ce qui change, ce qui reste

| | Voyage | E-commerce |
|---|---|---|
| Ce qui se périme | L'offre (prix calculé à la volée, `expiresAt`) | Le panier (stock et prix qui bougent) |
| Garde-fou de cohérence | `reprice_offer` puis `expectedPrice` | `cartVersion` et `expectedTotal` |
| Étape réversible | Aucune : la recherche est en lecture seule | Le panier : `set_cart_item` idempotent par construction |
| Écriture irréversible | `create_booking` → PNR | `place_order` → `orderId` |
| Après-vente | Servicing : change, cancel, rebooking | Retours et remboursements |

**Patterns communs**, à réutiliser tels quels :

- lecture d'abord, écriture ensuite ;
- un prix attendu (`expectedPrice`, `expectedTotal`) sur toute écriture qui engage de l'argent ;
- une idempotency key sur l'irréversible, et un retry avec la même clé après un timeout ;
- une approval hors du modèle, en deux appels avec la même clé ;
- des références (`passengerIds`, `shippingAddressId`, `paymentMethodId`) à la place des données personnelles.

## Règles d'exécution

| Situation | Règle |
|---|---|
| Timeout sur une lecture | Un retry, puis erreur remontée au modèle avec un hint. |
| Timeout sur une écriture | Le résultat est **inconnu, pas négatif** : rappeler avec la même idempotency key, jamais une nouvelle. |
| Erreur non retryable | Pas de retry ; le `hint` dit au modèle quoi proposer au voyageur. |
| Outil `destructiveHint` | Jamais d'auto-approval par le harness ; approval du voyageur obligatoire. |
| Scope manquant | Refus côté serveur, quelle que soit la demande du modèle. |

## Pièges et points d'attention

- Exposer un outil par endpoint : l'agent doit deviner l'ordre des appels et la logique métier.
- Laisser la confirmation dans le prompt (« demande toujours au voyageur ») : le modèle peut l'oublier ou être manipulé par une prompt injection.
- Générer une nouvelle idempotency key à chaque retry : c'est exactement ce qui crée les doubles réservations.
- Traiter un prix modifié comme une erreur technique : le modèle réessaie au lieu de consulter le voyageur.
- Faire transiter des données personnelles ou de paiement dans les arguments.

## Voir aussi

- [PoC MCP server voyage](../portfolio/poc-travel-mcp-server.md) : les trois tool contracts implémentés en Java avec Spring AI, et testés.
- [Intégrer un MCP server aux systèmes existants](integration-mcp-server.md) : comment ces outils sont branchés sur les backends.
- [A2A (Agent2Agent)](a2a.md)
- [Booking saga](../cas-usage-voyage/booking-saga.md)
- [Sécurité et délégation](../cas-usage-voyage/securite.md)
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)

## Sources

- Spécification MCP : <https://modelcontextprotocol.io> (tools, annotations, `listChanged`).
- Voir aussi les [références du parcours](../parcours/references.md) sur MCP et la sécurité des agents.
