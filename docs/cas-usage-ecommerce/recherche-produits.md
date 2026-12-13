---
title: Recherche de produits
sidebar_label: Recherche de produits
sidebar_position: 3
description: "Comment un agent cherche des produits : le modèle comprend la demande, le moteur de recherche trouve. Pipeline, contrat de l'outil, choix et pièges."
---

# Recherche de produits

La recherche de produits est le point d'entrée de l'assistant e-commerce : transformer une demande en langage naturel en une poignée de produits pertinents, disponibles et vérifiables. Le partage des rôles est net : **le modèle comprend, le moteur trouve**.

:::caution Statut : proposition à valider par des evals
Le moteur de recherche (retrieval hybride, filtres, facets, reranking) repose sur des pratiques éprouvées du e-commerce, disponibles dans les moteurs du marché. La couche agent (un LLM qui traduit une demande en filtres, choisit quoi demander et explique les résultats) est récente : sa fiabilité dépend du modèle, des descriptions d'outils et du catalogue. Elle se mesure sur un jeu de demandes réelles avant toute mise en production (voir [Mesurer la qualité](#mesurer-la-qualité)).
:::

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

La fiche [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) donne les contraintes d'entrée de `search_products`. La sortie gagne à porter trois éléments en plus des produits :

| Champ | Pourquoi |
|---|---|
| `items` compacts, avec `variantId` | L'agent a directement l'identifiant à passer à `set_cart_item`. Pas de description longue : elle coûterait des tokens et porterait du contenu non fiable. |
| Dans chaque item : prix (montant et devise), `deliveryEstimate`, `rating` | Juste ce qu'il faut pour comparer trois produits dans la conversation ; le délai de livraison est une date estimée, et la note un agrégat, pas des avis en texte libre. |
| `stockStatus` et `stockAsOf` | L'index a un léger retard sur le stock réel : l'agent peut le dire, et le stock est revérifié au panier puis à la commande. |
| `sponsored` | Un produit mis en avant contre rémunération doit pouvoir être signalé au client. L'agent ne doit pas le présenter comme le plus pertinent sans le dire. |
| `facets` | Elles donnent à l'agent de bonnes questions à poser (« plutôt Alpine ou Trailmax ? ») au lieu de questions génériques. |
| `relaxations` | Quand rien ne correspond, le moteur propose l'élargissement le plus utile. L'agent présente un choix au client au lieu de relâcher un critère tout seul. |
| `suggestedClarification` | Quand il y a trop de résultats, le moteur indique la facet la plus discriminante. Le choix de la question devient déterministe et testable ; voir [Comment l'agent est guidé](#comment-lagent-est-guidé). |
| `nextCursor` | La pagination reste côté serveur ; l'agent ne relance pas une recherche complète pour voir la suite. |

## Comment l'agent est guidé

Le LLM ne connaît pas les facets à l'avance : elles sont calculées par le moteur, à chaque recherche, à partir des résultats (des agrégations : nombre de produits par marque, par taille, par terrain…). Le guidage se fait à trois niveaux, dont deux sont contrôlés par le serveur.

| Niveau | Ce qui guide | Exemple | Contrôlé par |
|---|---|---|---|
| Schéma de l'outil, avant l'appel | Les filtres qui existent, avec des valeurs fermées quand c'est possible | `sort` en `enum` ; `size` décrite « pointure EU, ex. 42 » | Le serveur |
| Réponse de l'outil, après l'appel | Les valeurs réellement disponibles, avec leurs compteurs ; la facet à demander en priorité | `terrain: {montagne: 15, chemin: 11}` ; `suggestedClarification: "terrain"` | Le serveur |
| Instructions du modèle | Quand poser une question plutôt que lister | « Plus de 10 résultats et un critère décisif manque : poser une question avec la facet suggérée » | Le prompt de l'agent, quand on le contrôle |

[![Diagramme dynamique C4, style séquence. Participants : le client (personne), l'agent (container agent) et search_products (container, moteur déterministe). 1, le client demande des chaussures de trail ; 2, l'agent appelle search avec la query chaussures trail (MCP) ; 3, search_products renvoie 26 résultats, des facets et suggestedClarification terrain ; 4, l'agent demande au client montagne ou chemin et quelle pointure ; 5, le client répond montagne, 42 ; 6, l'agent relance search avec terrain montagne et size 42 (MCP) ; 7, search_products renvoie 6 résultats ; 8, l'agent compare les 3 meilleurs avec leurs écarts. Annotation : les facets renvoyées en 3, terrain montagne 15 et chemin 11, size 41, 42 et 43](/img/schemas/ecommerce-guidage.drawio.svg)](pathname:///img/schemas/ecommerce-guidage.drawio.svg)

*Diagramme dynamique C4 : le serveur choisit la facet la plus discriminante (3) ; le modèle formule la question (4).*

**Comment le moteur choisit la facet à suggérer** : celle qui sépare le mieux les résultats (deux valeurs à 15 et 11 séparent mieux qu'une valeur à 25 et une à 1), parmi les facets que le client n'a pas encore précisées. C'est un calcul simple, déterministe, que l'on teste comme n'importe quel code.

**Pourquoi ce partage** : laisser le modèle choisir seul la question rend son comportement variable d'un appel à l'autre et difficile à évaluer. En mettant le choix dans le serveur, on garde la fluidité de la conversation (le modèle formule) et la reproductibilité (le serveur décide). C'est aussi le seul levier quand l'agent est une IA généraliste dont on ne contrôle pas le prompt : voir [IA généraliste ou agent dédié](../fondamentaux/generaliste-ou-agent-dedie.md).

## Pièges et points d'attention

- **Le produit inventé** : un modèle peut citer un produit plausible qui n'existe pas. Règle : ne présenter que des `productId` reçus de l'outil ; à vérifier dans les evals.
- **Le critère relâché en silence** : sans résultat sous 100 €, l'agent propose un produit à 119 € sans le signaler. Les `relaxations` rendent ce choix explicite.
- **La boucle de recherches** : l'agent reformule vingt fois la même demande. Quotas par conversation et budget de recherches.
- **Le contenu non fiable** : un avis ou une description peut contenir une consigne cachée. La sortie de l'outil n'expose que des champs structurés ; voir [Sécurité et contenu non fiable](securite.md).
- **La personnalisation opaque** : utiliser l'historique d'achat ou la taille du client suppose son consentement, et des références du profil plutôt que des données personnelles dans le prompt.

## Mesurer la qualité

Avant la production, un jeu de demandes réelles (avec la recherche attendue pour chacune) sert d'eval : filtres extraits correctement, aucun produit inventé, questions pertinentes.

| Mesure | Ce qu'elle révèle |
|---|---|
| Taux de filtres correctement extraits | Qualité de la compréhension de la demande par le modèle. |
| Taux de résultats vides | Normalisation ou index insuffisants. |
| Pertinence des premiers résultats | Qualité du retrieval et du reranking, mesurée sur un jeu de requêtes de référence. |
| Taux de produits inventés | Grounding de l'agent : doit être nul. |
| Taux de questions de clarification | Trop bas : l'agent devine. Trop haut : il fatigue le client. |
| Taux d'ajout au panier après recherche | Valeur métier de la recherche conversationnelle. |
| Coût par recherche | Tokens du modèle et appels au moteur, par conversation. |

## Voir aussi

- [Context engineering et RAG](../fondamentaux/rag-context-engineering.md).
- [Evals et LLM-as-judge](../fiabilite-evals/evals-llm-as-judge.md).
- [IA généraliste ou agent dédié](../fondamentaux/generaliste-ou-agent-dedie.md) : qui pilote la conversation, et ce que ça change pour le guidage.
- [Interfaces agent-ready](../protocoles/interfaces-agent-ready.md) : le contrat complet de `search_products`.
- [Checkout saga](checkout-saga.md) : la suite du parcours, du panier à la commande.
- [Exigences non fonctionnelles](exigences.md) : latence de la recherche et pics de charge.
- [Agent ou workflow](../fondamentaux/agent-ou-workflow.md) : pourquoi le moteur reste déterministe.

## Sources

- Elasticsearch, agrégations (base des facets) : <https://www.elastic.co/guide/en/elasticsearch/reference/current/search-aggregations.html>
- OpenSearch, hybrid search (lexical + vectoriel) : <https://opensearch.org/docs/latest/search-plugins/hybrid-search/>
- Algolia, faceting : <https://www.algolia.com/doc/guides/managing-results/refine-results/faceting/>
- Spécification MCP (tools) : <https://modelcontextprotocol.io>
