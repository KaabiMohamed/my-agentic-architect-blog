---
title: Recherche de produits
sidebar_label: Recherche de produits
sidebar_position: 3
description: "Comment un agent cherche des produits : le modèle comprend la demande, le moteur de recherche trouve. Pipeline, contrat de l'outil, choix et pièges."
---

# Recherche de produits

La recherche de produits est le point d'entrée de l'assistant e-commerce : transformer une demande en langage naturel en une poignée de produits pertinents, disponibles et vérifiables. Le partage des rôles est net : **le modèle comprend, le moteur trouve**.

:::tip En bref
- Le modèle traduit la demande en critères (`query` + filtres) et pose une question quand elle est ambiguë.
- Le moteur de recherche, derrière `search_products`, reste **déterministe** : normalisation, retrieval hybride, filtres, reranking.
- La réponse est **compacte** : quelques produits, des facets pour guider la conversation, des relaxations quand rien ne correspond.
- L'agent ne cite **que** des produits renvoyés par l'outil : jamais de produit inventé.
- Le texte du catalogue (avis, fiches vendeurs) est une **donnée non fiable**.
:::

## Le pipeline

[![Pipeline de recherche : le client formule une demande, l'agent la traduit en query et filtres puis appelle search_products ; le moteur normalise, fait un retrieval hybride sur le search index (texte et embeddings), filtre sur le stock, le prix et la taille, reranke selon la pertinence et les règles métier, puis renvoie une réponse compacte avec items, facets et relaxations](/img/schemas/ecommerce-recherche.drawio.svg)](pathname:///img/schemas/ecommerce-recherche.drawio.svg)

*Le modèle comprend la demande et explique les résultats ; le moteur trouve les produits.*

| Étape | Qui | Ce qui se passe | Pourquoi ici |
|---|---|---|---|
| 1. Comprendre | Agent (modèle) | « Des chaussures de trail en 42, moins de 100 € » devient `query: "chaussures trail"`, `size: "42"`, `maxPrice: 100`. | C'est ce que le modèle fait le mieux : interpréter le langage naturel, gérer le contexte de la conversation. |
| 2. Clarifier | Agent (modèle) | Si un critère décisif manque (pointure, usage, budget), l'agent pose une question au lieu de deviner. | Une question coûte un tour de conversation ; une recherche à côté en coûte plusieurs. |
| 3. Normaliser | Moteur | Synonymes (« baskets » → « sneakers »), tailles (EU, US, UK), unités, devises. | Règles déterministes et testables, que le modèle n'a pas à réinventer à chaque appel. |
| 4. Retrieval hybride | Moteur | Recherche lexicale (mots exacts, références, marques) et vectorielle (sens proche) sur le search index. | Le lexical retrouve « Speedgoat 5 », le vectoriel retrouve « chaussure pour courir en montagne ». L'un sans l'autre rate une partie des demandes. |
| 5. Filtrer | Moteur | Stock disponible, prix, taille, livraison possible. | Un produit indisponible proposé au client fait perdre un tour et la confiance. |
| 6. Reranker | Moteur | Pertinence, puis règles métier (disponibilité, marge, mise en avant). | Le classement final dépend de règles que l'entreprise doit maîtriser et auditer, pas le modèle. |
| 7. Répondre | Moteur | 5 produits au plus, avec facets et relaxations. | Chaque champ coûte des tokens ; le client ne compare pas 50 produits. |
| 8. Expliquer | Agent (modèle) | L'agent compare les produits et justifie, en ne citant que les résultats reçus. | Le modèle apporte la valeur conversationnelle ; le moteur apporte la vérité. |

## Pourquoi ne pas laisser le modèle chercher seul

| Option écartée | Problème |
|---|---|
| Donner tout le catalogue au modèle dans le contexte | Impossible au-delà de quelques centaines de produits ; coût en tokens énorme ; données vite périmées. |
| Laisser le modèle « connaître » les produits | Il invente des références, des prix et des disponibilités. |
| Exposer un outil par filtre (`filter_by_size`, `filter_by_price`…) | L'agent doit enchaîner les appels et deviner l'ordre : plus de tours, plus d'erreurs. |
| Une recherche vectorielle seule | Elle rate les références exactes, les marques et les codes produits. |

## Le contrat de l'outil, version enrichie

La fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) donne l'input schema de `search_products`. La sortie gagne à porter trois éléments en plus des produits :

```json
{
  "items": [
    {
      "productId": "P-8812",
      "variantId": "P-8812-42",
      "name": "Chaussure de trail Alpine 4",
      "price": { "amount": 94.90, "currency": "EUR" },
      "stockStatus": "IN_STOCK",
      "deliveryEstimate": "2026-12-03",
      "rating": 4.4,
      "sponsored": false
    }
  ],
  "facets": {
    "brand": ["Alpine", "Rocky", "Trailmax"],
    "size": ["41", "42", "43"],
    "priceRange": { "min": 59.90, "max": 99.00 }
  },
  "relaxations": [
    { "change": "maxPrice: 100 → 120", "resultCount": 12 }
  ],
  "stockAsOf": "2026-11-29T14:02:00Z",
  "nextCursor": "c-2"
}
```

| Champ | Pourquoi |
|---|---|
| `items` compacts, avec `variantId` | L'agent a directement l'identifiant à passer à `set_cart_item`. Pas de description longue : elle coûterait des tokens et porterait du contenu non fiable. |
| `stockStatus` et `stockAsOf` | L'index a un léger retard sur le stock réel : l'agent peut le dire, et le stock est revérifié au panier puis à la commande. |
| `sponsored` | Un produit mis en avant contre rémunération doit pouvoir être signalé au client. L'agent ne doit pas le présenter comme le plus pertinent sans le dire. |
| `facets` | Elles donnent à l'agent de bonnes questions à poser (« plutôt Alpine ou Trailmax ? ») au lieu de questions génériques. |
| `relaxations` | Quand rien ne correspond, le moteur propose l'élargissement le plus utile. L'agent présente un choix au client au lieu de relâcher un critère tout seul. |
| `nextCursor` | La pagination reste côté serveur ; l'agent ne relance pas une recherche complète pour voir la suite. |

## Pièges et points d'attention

- **Le produit inventé** : un modèle peut citer un produit plausible qui n'existe pas. Règle : ne présenter que des `productId` reçus de l'outil ; à vérifier dans les evals.
- **Le critère relâché en silence** : sans résultat sous 100 €, l'agent propose un produit à 119 € sans le signaler. Les `relaxations` rendent ce choix explicite.
- **La boucle de recherches** : l'agent reformule vingt fois la même demande. Quotas par conversation et budget de recherches.
- **Le contenu non fiable** : un avis ou une description peut contenir une consigne cachée. La sortie de l'outil n'expose que des champs structurés ; voir [Sécurité et contenu non fiable](securite.md).
- **La personnalisation opaque** : utiliser l'historique d'achat ou la taille du client suppose son consentement, et des références du profil plutôt que des données personnelles dans le prompt.

## Mesurer la qualité

| Mesure | Ce qu'elle révèle |
|---|---|
| Taux de résultats vides | Normalisation ou index insuffisants. |
| Pertinence des premiers résultats | Qualité du retrieval et du reranking, mesurée sur un jeu de requêtes de référence. |
| Taux de produits inventés | Grounding de l'agent : doit être nul. |
| Taux de questions de clarification | Trop bas : l'agent devine. Trop haut : il fatigue le client. |
| Taux d'ajout au panier après recherche | Valeur métier de la recherche conversationnelle. |
| Coût par recherche | Tokens du modèle et appels au moteur, par conversation. |

## Voir aussi

- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat complet de `search_products`.
- [Checkout saga](checkout-saga.md) : la suite du parcours, du panier à la commande.
- [Exigences non fonctionnelles](exigences.md) : latence de la recherche et pics de charge.
- [Agent ou workflow](../fondamentaux/agent-ou-workflow.md) : pourquoi le moteur reste déterministe.
