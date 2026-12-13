---
title: ACP (Agentic Commerce Protocol)
sidebar_label: ACP (Agentic Commerce Protocol)
sidebar_position: 4.5
description: "Protocole ouvert d'OpenAI et Stripe qui permet à un agent IA de mener un checkout chez un marchand, avec un paiement délégué par token à usage unique, sans devenir merchant of record."
---

# ACP (Agentic Commerce Protocol)

L'Agentic Commerce Protocol (ACP) est le protocole ouvert qui permet à un agent IA d'acheter chez un marchand au nom d'un acheteur : il ouvre une checkout session, la complète, puis la paie avec un token délégué, borné et à usage unique. Le marchand reste merchant of record et garde ses propres rails de paiement.

:::note Homonyme
L'acronyme ACP désigne aussi l'Agent Communication Protocol d'IBM, un protocole d'échange entre agents qui a fusionné avec [A2A](a2a.md) en 2025. Cette page traite uniquement de l'Agentic Commerce Protocol, consacré au commerce.
:::

:::tip En bref
- ACP standardise l'achat mené par un agent : la checkout session (create, update, complete, cancel) et le delegated payment.
- Le marchand reste **system of record** et merchant of record : il calcule les prix, les taxes et la livraison, crée la commande et paie avec son propre PSP.
- L'agent ne voit jamais la carte en clair côté marchand : il obtient du PSP du marchand un **token à usage unique**, borné par une *allowance* (session, marchand, montant maximum, expiration).
- Chaque POST porte une `Idempotency-Key` obligatoire. Le marchand rejoue la réponse d'origine, sans rejouer les effets de bord.
- Le protocole est maintenu par OpenAI et Stripe, en statut beta, avec des versions datées. Son concurrent direct est [UCP](ucp.md) : un même cœur de checkout peut servir les deux par deux adaptateurs fins.
:::

## Problème traité

Un agent qui sait recommander un produit ne sait pas l'acheter de façon standard. Sans protocole commun, chaque surface de conversation négocie une intégration propriétaire avec chaque marchand. Deux options existent alors, et aucune n'est bonne :

- **L'agent devient revendeur** : il encaisse et reverse. Il hérite alors des remboursements, des litiges, de la fraude et de la conformité.
- **L'agent pilote le site web du marchand** : un navigateur automatisé remplit un formulaire fait pour un humain. Le résultat est fragile, lent et difficile à sécuriser.

ACP propose une troisième voie. Le marchand expose une API de checkout prévue pour un agent, et le paiement passe par un credential délégué que seul le PSP du marchand sait utiliser.

## Origine, gouvernance et versions

- **Origine** : spécification publiée par OpenAI et Stripe le 29 septembre 2025, en même temps que l'achat intégré dans ChatGPT (« Instant Checkout »). Les détails du lancement viennent des annonces des deux éditeurs (à vérifier sur ces sources).
- **Licence et statut** : Apache 2.0, statut `beta`. La plupart des RFC sont encore marquées *Draft* ou *Proposal*.
- **Premières implémentations** : OpenAI (pour les surfaces agent comme ChatGPT) et Stripe (outillage marchand et paiement). Le changelog 2025-12-12 cite des retours d'adaptateurs réalisés chez URBN et Etsy. L'adoption réelle par les marchands et par d'autres agents n'est pas documentée dans la spécification (à vérifier).
- **Gouvernance** : un Technical Steering Committee (TSC) d'au plus 7 sièges, un par organisation. Les sièges actuels sont OpenAI, Stripe et Meta ; l'arrivée de Meta figure dans le changelog non publié. Les membres sont nommés par les deux *Founding Maintainers* (OpenAI et Stripe), qui gardent un droit de veto « en dernier recours ».
- **Évolution** : les changements majeurs passent par une SEP (Specification Enhancement Proposal), avec 7 jours ouvrés de revue publique et un vote à la majorité simple du TSC. Des *Domain Working Groups* peuvent adapter ACP à un secteur (voyage, épicerie, dons…). Le transfert vers une fondation neutre est un objectif déclaré, sans date et sous conditions (communauté active, adoption large).

ACP utilise des **versions datées** (`YYYY-MM-DD`). Chaque version est un instantané complet ; le client envoie la version voulue dans un en-tête `API-Version`.

| Version | Apport principal |
| --- | --- |
| 2025-09-29 | Version initiale : agentic checkout et delegate payment. |
| 2025-12-12 | Fulfillment enrichi ; changements cassants tirés des premiers adaptateurs. |
| 2026-01-16 | Authentication provider (3DS) dans la checkout session. |
| 2026-01-30 | Capability negotiation, payment handlers (cassant), framework d'extensions et extension discount. |
| 2026-04-17 | Discovery (`/.well-known/acp.json`), cart, product feed, orders, delegate authentication, binding MCP, signature des webhooks. |
| Non publiée | Intent traces (exemples), prix suggéré avec provenance du feed, détails de fulfillment au complete, alignement du schéma de commande. |

À la date de cette page (décembre 2026), 2026-04-17 est la dernière version publiée du dépôt consulté.

## Les rôles

| Rôle | Responsabilité dans ACP |
| --- | --- |
| Acheteur | Exprime son intention, voit le total, confirme l'achat, fournit son moyen de paiement à l'agent. |
| Agent | Surface de conversation : appelle l'API du marchand, présente l'état de la session, obtient le token délégué. Il n'est pas merchant of record. |
| Marchand (seller) | Expose l'API de checkout, calcule prix, taxes et livraison, crée la commande, émet les webhooks de commande. |
| PSP du marchand | Expose `delegate_payment`, émet le token borné par l'allowance, puis autorise le paiement quand le marchand le présente. |

## Les briques

### Discovery et capability negotiation

Avant toute session, l'agent peut lire un document public, `/.well-known/acp.json`. Il y trouve :

- la version du protocole ;
- l'URL de base de l'API ;
- les transports offerts (`rest`, `mcp`) ;
- les services et extensions stables du marchand.

Ce document est public et ne doit jamais énumérer les marchands d'une plateforme multi-marchands, ce qui permettrait de les recenser.

La négociation fine se fait **à la création de chaque session** :

1. l'agent envoie un objet `capabilities` (moyens de paiement, interventions qu'il sait gérer, extensions) ;
2. le marchand répond avec l'**intersection** des capacités communes.

Une incompatibilité, par exemple un 3DS exigé que l'agent ne sait pas afficher, est ainsi détectée avant toute autorisation de paiement.

### Agentic checkout : la checkout session

La checkout session est la ressource centrale. Le marchand renvoie à chaque réponse l'**état autoritatif complet** : lignes, taxes, options de livraison, totaux en unités mineures, messages et liens vers les politiques (CGU, retours). L'agent affiche cet état ; il ne recalcule rien.

| Opération | Effet |
| --- | --- |
| Create | Ouvre la session à partir d'articles et, en option, de l'acheteur et de l'adresse. |
| Update | Modifie les articles, l'adresse ou l'option de livraison choisie. |
| Retrieve | Relit l'état autoritatif courant. |
| Complete | Présente le paiement ; le marchand **doit** créer la commande. |
| Cancel | Annule une session ni complétée ni annulée, avec en option une intent trace. |

| Statut (RFC) | Signification |
| --- | --- |
| `not_ready_for_payment` | Il manque une information : adresse, option de livraison, correction d'un article. |
| `ready_for_payment` | Les totaux sont définitifs ; l'agent peut obtenir le token et compléter. |
| `authentication_required` | Le marchand exige une authentification (3DS) ; le complete doit porter le résultat. |
| `in_progress` | Traitement en cours. |
| `completed`, `canceled` | États finaux. |

Le schéma 2026-04-17 ajoute à cette liste `incomplete`, `requires_escalation`, `pending_approval`, `complete_in_progress` et `expired`, proches des statuts d'UCP. Leur sémantique n'est pas encore décrite dans les RFC (à vérifier avant de s'y appuyer).

[![Diagramme dynamique en style séquence entre quatre éléments : l'acheteur (personne), l'agent (système logiciel, surface de conversation), le marchand (système logiciel, ACP server et merchant of record) et le PSP du marchand (système externe qui expose delegate_payment) ; le marchand et son PSP forment le groupe des rails du merchant of record (étapes 10 et 11). 1. L'agent crée la session (items, capabilities) en ACP ; 2. le marchand répond not_ready_for_payment avec les payment handlers ; 3. l'agent met à jour la session (adresse, livraison) ; 4. le marchand répond ready_for_payment avec les totaux autoritatifs ; 5. l'agent montre le total exact à l'acheteur ; 6. l'acheteur confirme l'achat ; 7. l'agent appelle delegate_payment (carte et allowance) chez le PSP du marchand ; 8. le PSP renvoie un token à usage unique ; 9. l'agent complète la session avec ce token et une Idempotency-Key ; 10. le marchand autorise le paiement avec le token chez son PSP ; 11. le PSP accorde l'autorisation ; 12. le marchand renvoie completed et la commande ; 13. le marchand émet des webhooks de commande signés.](/img/schemas/acp-checkout.drawio.svg)](pathname:///img/schemas/acp-checkout.drawio.svg)

*Diagramme dynamique C4 : la session se prépare chez le marchand ; le paiement passe par un token délégué que seul le PSP du marchand sait utiliser.*

### Delegated payment : un token à usage unique

C'est la brique qui distingue ACP. L'agent ne transmet pas la carte au marchand. Il appelle `delegate_payment` chez le **PSP du marchand** et reçoit un token de coffre-fort (*vault token*, appelé *Shared Payment Token* ou SPT dans la RFC des payment handlers) qui ne vaut que dans une **allowance** :

| Champ de l'allowance | Rôle | Pourquoi |
| --- | --- | --- |
| `reason` | Toujours `one_time` | Un token ne sert qu'à un seul achat ; un rejeu est inutile. |
| `max_amount`, `currency` | Plafond en unités mineures | Le marchand ne peut pas débiter plus que ce que l'acheteur a vu. |
| `checkout_session_id` | Lie le token à une session | Un token volé ne sert pas sur un autre panier. |
| `merchant_id` | Lie le token à un marchand | Un token volé ne sert pas chez un autre marchand. |
| `expires_at` | Fin de validité | Un token oublié ne reste pas exploitable. |

La requête porte aussi des `risk_signals` (score et action de l'agent contre le *card testing*) et des métadonnées de corrélation.

Depuis 2026-01-30, le marchand déclare ses moyens de paiement sous forme de **payment handlers**. Chaque handler annonce :

- le PSP à appeler et l'identifiant du compte marchand ;
- si la délégation est requise (`requires_delegate_payment`, recommandé) ;
- si l'agent doit être conforme PCI (`requires_pci_compliance`).

Les handlers *seller-backed* (carte enregistrée, carte cadeau, points, avoir) se résolvent chez le marchand, sans transfert de credential.

### Product feed

Le product feed répond à la question qui précède le checkout : que vend ce marchand, et quel identifiant passer à la session ? Le marchand pousse son catalogue vers un service de feed **hébergé par l'agent** :

- un dépôt de fichiers pour un remplacement complet ;
- une API pour des mises à jour partielles par produit.

Le feed est une surface de découverte : la checkout session reste seule autoritative pour le prix, les taxes et la disponibilité. Le changelog non publié ajoute un `suggested_price` avec sa provenance (feed, version, date). Le marchand peut ainsi honorer un prix affiché à l'acheteur selon sa propre politique.

### Extensions : l'exemple du discount

Une extension est une capacité optionnelle négociée dans `capabilities.extensions`. La première est l'extension **discount** :

- codes promo saisis par l'acheteur ;
- remises automatiques ;
- répartition de chaque remise par ligne ;
- codes refusés signalés dans `messages[]` avec un code d'erreur.

Un marchand peut ainsi l'adopter sans toucher au cœur du protocole.

### Binding MCP

Depuis 2026-04-17, ACP a un second transport à côté de REST : cinq outils MCP, un par opération de session. Le binding ne change aucune sémantique.

- Les en-têtes HTTP passent dans un objet `meta` : version, idempotency key, signature.
- L'authentification se fait au niveau de la connexion MCP, jamais dans les arguments d'un outil.
- Toutes les erreurs ACP prennent le même code JSON-RPC : le client doit lire l'objet d'erreur ACP qu'il contient, pas le code.

Un marchand qui expose déjà un MCP server, comme dans [Intégrer un MCP server](integration-mcp-server.md), peut donc servir ACP sans second point d'entrée HTTP.

### Intent traces

Quand l'acheteur abandonne, l'agent peut joindre au cancel une *intent trace* : un `reason_code` parmi dix (prix, frais de port, délai, adéquation du produit, confiance, politique de retour…) et un court résumé. Le marchand sait pourquoi la vente a échoué, sans pistage publicitaire. La RFC est au stade *Proposal*. La trace ne doit transporter aucune donnée personnelle superflue.

### Messages et intervention requise

ACP distingue deux familles d'erreurs :

- **`Error`** : une erreur HTTP plate (`type`, `code`, `message`, `param`) quand la requête est invalide ;
- **`MessageError`** : un message dans une session valide, quand le problème se règle par la conversation (article épuisé, email invalide, paiement refusé).

Le champ `resolution` d'un message dit **qui** doit agir :

| `resolution` | Qui agit | Exemple |
| --- | --- | --- |
| `recoverable` | L'agent, par l'API | Choisir une autre variante, corriger un champ. |
| `requires_buyer_input` | L'acheteur | Une information que l'API ne sait pas collecter. |
| `requires_buyer_review` | L'acheteur, avant la commande | Une règle réglementaire, de politique ou d'éligibilité exige son accord. |

Le code `intervention_required` signale une intervention exigée par le marchand (3DS, biométrie) que l'agent n'a pas déclarée dans ses capacités. Il se distingue de `requires_3ds`, renvoyé quand l'agent tente un complete sans le résultat d'authentification attendu.

### Orders et webhooks

Après le complete, le marchand émet des webhooks de commande vers l'agent : création, puis mises à jour. Ils transportent :

- les lignes, avec les quantités commandées et expédiées ;
- les expéditions, avec leurs événements ;
- les ajustements : remboursements, avoirs, retours, litiges.

L'agent peut ainsi répondre à « où est ma commande ? » sans scraper le site du marchand.

## Merchant of record

ACP ne déplace pas la responsabilité commerciale. La RFC du checkout le pose en principe : le marchand reste **system of record** des commandes, paiements, taxes et conformité. L'autorisation et le règlement passent par **son** PSP.

| Sujet | Qui en répond |
| --- | --- |
| Prix, taxes, frais de livraison | Le marchand, dans l'état autoritatif de la session. |
| Encaissement, remboursement, litige | Le marchand, avec son PSP. |
| Fraude | Le marchand décide ; l'agent fournit des `risk_signals`. |
| Relation client après achat | Le marchand ; l'agent relaie les webhooks. |
| Présentation et confirmation de l'achat | L'agent, sur sa surface. |

C'est la grande différence avec un agent revendeur : l'agent n'a ni à encaisser ni à porter le risque.

## Sécurité

| Sujet | Mesure ACP |
| --- | --- |
| Authentification | `Authorization: Bearer` obligatoire sur chaque appel ; en MCP, au niveau de la connexion. |
| Intégrité et fraîcheur | `Signature` sur le JSON canonique et `Timestamp` (RFC 3339), recommandés, avec une fenêtre de dérive bornée. |
| Webhooks | Signature HMAC-SHA256 obligatoire (`Merchant-Signature`, au format `t=…,v1=…`) ; rejet hors d'une fenêtre recommandée de 300 s contre le rejeu. |
| Idempotence | `Idempotency-Key` obligatoire sur tout POST, portée par identité authentifiée et par endpoint, conservée au moins 24 h. |
| Données de carte | Le marchand ne reçoit qu'un token ; les logs ne contiennent jamais de PAN ni de CVC ; TLS 1.3 obligatoire. |
| Contenu affiché | Le markdown des messages et des disclosures est en CommonMark sans HTML brut ; l'agent le rend avec un parser qui neutralise le HTML. |

Les règles d'idempotence méritent d'être lues en détail, car elles cadrent la conception côté marchand :

| Situation | Réponse du marchand | L'agent peut-il réessayer ? |
| --- | --- | --- |
| Même clé, même corps | Réponse d'origine, même statut HTTP, sans rejouer les effets de bord | Sans objet |
| POST sans clé | 400 `idempotency_key_required` | Oui, en ajoutant la clé |
| Même clé, corps différent | 422 `idempotency_conflict` | Non |
| Même clé, requête d'origine encore en cours | 409 `idempotency_in_flight`, avec `Retry-After` | Oui, après le délai |
| Réponse 5xx | Jamais mise en cache : un retry est traité comme une requête neuve | Oui |

Pour comparer deux corps, `null` et l'absence d'un champ sont différents : `null` efface le champ, l'absence le laisse intact. La RFC recommande d'enregistrer la clé et l'opération métier dans la même transaction, et de prévoir des points de reprise quand une opération touche un système externe comme le PSP.

## Quand l'humain reprend la main

ACP prévoit plusieurs points de retour vers l'acheteur. Aucun ne passe par le modèle seul.

| Moment | Mécanisme |
| --- | --- |
| Avant le paiement | L'agent montre l'état `ready_for_payment` et l'acheteur confirme ; le token n'est demandé qu'ensuite. |
| Authentification forte | Statut `authentication_required` : l'agent conduit le 3DS (ou le délègue à un *authentication provider*), puis renvoie le résultat au complete. |
| Intervention impossible pour l'agent | `intervention_required` : l'agent doit renvoyer l'acheteur vers un parcours qui sait la conduire (à vérifier : le protocole ne normalise pas encore ce renvoi comme le `continue_url` d'UCP). |
| Règle d'éligibilité ou réglementaire | Message `requires_buyer_review` : l'acheteur doit valider avant la commande. |
| Abandon | Cancel avec intent trace. |

## ACP face à UCP

Les deux protocoles visent le même parcours : un agent qui achète chez un marchand resté merchant of record. Ils diffèrent surtout par leur gouvernance, leur transport et leur modèle de paiement. Le détail d'UCP est dans la fiche [UCP](ucp.md).

| Critère | ACP | UCP |
| --- | --- | --- |
| Porteurs | OpenAI et Stripe (maintainers), Meta au TSC | Co-développé notamment par Google et Shopify, selon le site du projet |
| Gouvernance | TSC de 7 sièges au plus, veto des Founding Maintainers, fondation neutre envisagée | Governing Council (Google et Shopify membres permanents, Stripe depuis avril 2026) et Tech Council, d'après la fiche UCP |
| Versions | Datées, `API-Version` par requête | Datées, version choisie dans le profil |
| Découverte | `/.well-known/acp.json`, puis `capabilities` par session | Profil `/.well-known/ucp`, négociation de capacités |
| Transports | REST et binding MCP | REST, MCP, A2A et transport embarqué |
| Statuts du checkout | `not_ready_for_payment`, `ready_for_payment`, `authentication_required`, `completed`… | `incomplete`, `requires_escalation`, `ready_for_complete`, `complete_in_progress`, `completed` |
| Reprise par l'humain | Messages avec `resolution`, interventions négociées (3DS, biométrie) | `requires_escalation` et renvoi par `continue_url` |
| Paiement | `delegate_payment` chez le PSP du marchand : token à usage unique sous allowance ; payment handlers | Payment handlers, credentials opaques, mandats AP2 en extension optionnelle |
| Signatures | `Signature` et `Timestamp` recommandés ; webhooks en HMAC | HTTP Message Signatures (RFC 9421), clés publiées dans le profil |
| Idempotence | `Idempotency-Key` obligatoire sur tout POST, règles détaillées | Idempotency key, réutilisée pour reprendre un complete perdu |

Une convergence est visible : le schéma ACP 2026-04-17 reprend des statuts proches de ceux d'UCP. Rien dans les deux dépôts n'annonce toutefois de fusion (à surveiller).

## Ce que l'architecte doit trancher

| Décision | Options | Critère |
| --- | --- | --- |
| Exposer ACP, UCP ou les deux | Un seul protocole, ou deux adaptateurs sur un même cœur | Les surfaces agent où se trouvent les acheteurs ; le coût d'un second adaptateur est faible si le cœur est propre. |
| Transport | REST seul, ou REST et MCP | Un MCP server déjà en place, et les agents visés. |
| Approval | Confirmation sur la surface de l'agent, ou accord complémentaire du marchand | Le risque du panier (montant, catégorie réglementée) et la confiance accordée à la plateforme agent. |
| Moyens de paiement | Token délégué seul, ou aussi des handlers seller-backed | La part de clients déjà connus du marchand (carte enregistrée, points). |
| Catalogue | Product feed poussé vers l'agent, ou découverte par d'autres moyens | La fraîcheur des prix et du stock que le marchand peut garantir. |
| Version | Suivre la dernière version datée, ou en supporter plusieurs | Les changements cassants (payment handlers en 2026-01-30) et le rythme des agents clients. |

## Quand l'utiliser, quand l'éviter

| Utiliser ACP quand… | Éviter ou différer ACP quand… |
| --- | --- |
| Les acheteurs visés passent par une surface agent qui parle ACP. | Aucun agent visé ne parle ACP : un MCP server maison ou UCP couvre mieux le besoin. |
| Le marchand veut rester merchant of record et garder son PSP. | Le PSP du marchand n'expose pas `delegate_payment` et aucun handler ne convient (à vérifier auprès du PSP). |
| Le panier est standard : articles, livraison, taxes, remise. | Le parcours exige une configuration complexe ou un devis négocié : une mission [A2A](a2a.md) ou un parcours humain convient mieux. |
| Le marchand veut connaître les raisons d'abandon (intent traces). | Le statut beta et les changements cassants sont inacceptables pour le calendrier du projet. |

## Application : la plateforme e-commerce du blog

Le [cas e-commerce](../cas-usage-ecommerce/index.md) a déjà ses interfaces agent-ready : `search_products`, `set_cart_item` et `place_order`, avec une [checkout saga](../cas-usage-ecommerce/checkout-saga.md) derrière. ACP ne remplace pas ce cœur : il ajoute une façade normalisée devant.

### Où se branche le checkout ACP

| Étape ACP | Équivalent dans la plateforme | Règle |
| --- | --- | --- |
| Create et update | Préparation réversible : panier, revue | La session ACP joue le rôle du panier versionné ; chaque réponse fige une `cartVersion` interne. |
| `ready_for_payment` | Revue du panier par le client | Les totaux renvoyés sont ceux que la saga utilisera, sans recalcul. |
| Complete | Démarrage de la saga : stock, autorisation, OMS | Le complete ne démarre la saga que si la session n'a pas changé depuis l'état présenté. |
| `completed` | Commande confirmée | Renvoyé quand l'OMS a créé la commande ; la capture reste à l'expédition. |
| Échec d'une étape | Compensations de la saga | Paiement refusé : stock libéré, message `payment_declined`. Stock épuisé : message `out_of_stock`. |

Si le prix ou le stock change entre `ready_for_payment` et le complete, le cœur refuse : il renvoie la session à jour avec un message, comme `CART_CHANGED` dans `place_order`. L'acheteur revoit alors le nouveau total.

### Token délégué et PSP du marchand

- Le handler publié dans la session désigne **le PSP actuel de la plateforme**. Le token est donc émis par ce PSP, pour le compte de la plateforme.
- L'étape « autoriser le paiement » de la saga utilise ce token au lieu d'une référence `paymentMethodId` du profil. Le port Paiement du cœur reste le même : seul le type de credential change.
- Avant d'autoriser, le cœur vérifie que le total ne dépasse pas `max_amount` et que le token porte bien cette session. Le PSP l'impose aussi, mais une double vérification évite un aller-retour voué à l'échec.
- **Points à vérifier avec le PSP** : la capture différée à l'expédition avec un token `one_time`, la capture partielle d'une commande scindée, et la possibilité de réessayer après un refus. Sinon, l'acheteur devra fournir un nouveau token.

### Idempotence

Deux niveaux coexistent, et il ne faut pas les confondre :

1. **L'`Idempotency-Key` HTTP** protège une requête : l'adaptateur rejoue la réponse stockée. La clé et l'opération sont écrites dans la même transaction, comme le recommande la RFC et comme le décrit [Outbox et idempotence](../conception/outbox-idempotence.md).
2. **L'identifiant de la saga** protège l'intention d'acheter. Il dérive de la checkout session, pas de la clé HTTP. Si l'agent renvoie un complete avec une nouvelle clé après un 5xx (que la RFC interdit de mettre en cache), la saga existante répond, et aucune seconde commande n'est créée.

Si la saga dépasse le temps de réponse, un retry avec la même clé reçoit `idempotency_in_flight` et un `Retry-After`. C'est l'équivalent du statut `IN_PROGRESS` de `place_order`.

### Approval

Dans le cas e-commerce, l'approval naît hors du modèle, sur l'app du client (`PENDING_APPROVAL`). Avec ACP, l'acheteur confirme sur la surface de l'agent, et le token délégué borné par l'allowance en est la trace vérifiable : montant maximum, session, marchand. Pour la plateforme, deux options :

| Option | Compromis | Quand |
| --- | --- | --- |
| Accepter la confirmation de la surface agent | Pas de friction ; la plateforme fait confiance à l'agent pour l'affichage du total et la confirmation. | Paniers courants, agent identifié et authentifié. |
| Exiger un accord complémentaire de la plateforme | Friction et abandon accrus ; contrôle total. | Montant élevé, catégorie réglementée, client à risque : message `requires_buyer_review` ou intervention négociée. |

La règle « pas de commande sans accord sur un état précis » ne change pas. Seule change la source de l'accord, et ce choix mérite un ADR (voir [Approval hors du modèle](../portfolio/adr-003-approval-hors-modele.md)).

### Deux adaptateurs fins, un même cœur

L'[architecture hexagonale](../conception/architecture-hexagonale.md) donne la forme : ACP et UCP sont deux **adaptateurs entrants** devant un même port Checkout.

[![Diagramme de composants du container Checkout, dans la plateforme e-commerce (merchant of record). Éléments : l'agent ACP et l'agent UCP (systèmes externes) ; dans le container Checkout, l'adaptateur ACP (statuts et messages ACP, token délégué, webhooks signés), l'adaptateur UCP (statuts UCP, continue_url, handlers et mandats, signatures HTTP) et le cœur de checkout (session et cartVersion, totaux autoritatifs, idempotency store, règles d'approval, port Paiement) ; dans la plateforme, l'orchestrator (checkout saga), le WMS (stock) et l'OMS (commandes) ; hors de la plateforme, le PSP du marchand (système externe). Relations : l'agent ACP appelle l'adaptateur ACP en REST ou MCP ; l'agent UCP appelle l'adaptateur UCP en REST, MCP ou A2A ; chaque adaptateur appelle le port Checkout du cœur ; le cœur lance la checkout saga de l'orchestrator, qui réserve le stock dans le WMS, crée la commande dans l'OMS et autorise le paiement chez le PSP du marchand.](/img/schemas/acp-ucp-adaptateurs.drawio.svg)](pathname:///img/schemas/acp-ucp-adaptateurs.drawio.svg)

*Diagramme de composants C4 : les adaptateurs traduisent ; le cœur décide une seule fois.*

| Responsabilité | Adaptateur (ACP ou UCP) | Cœur de checkout |
| --- | --- | --- |
| Format des requêtes et des réponses | Oui | Non |
| Correspondance des statuts | Oui : `ready_for_payment` d'un côté, `ready_for_complete` de l'autre | Non : un seul cycle de vie interne |
| Signatures, en-têtes, version | Oui | Non |
| Prix, taxes, stock, remises | Non | Oui |
| Idempotence de l'intention, approval | Non | Oui |
| Credential de paiement | Extrait le token ou le mandat | Le passe au port Paiement |
| Événements de commande | Formate et signe le webhook de son protocole | Publie un événement dans l'outbox |

Le test de bonne santé est simple : ajouter un troisième protocole ne doit modifier aucune règle métier. Un test sur le protocole d'origine, dans le cœur, signale une fuite.

## Pièges

- **Recalculer les totaux côté agent.** Le seul état valide est l'état autoritatif renvoyé par le marchand ; l'agent l'affiche tel quel.
- **Confondre `Idempotency-Key` et identité de la commande.** Une nouvelle clé après un 5xx ne doit pas créer une seconde commande : la saga est identifiée par la session.
- **Mettre en cache une réponse 5xx sous la clé d'idempotence.** La RFC l'interdit : le retry doit être traité comme une requête neuve.
- **Envoyer `null` pour « ne rien changer ».** `null` efface le champ ; l'absence le laisse intact. Un sérialiseur qui confond les deux efface des données.
- **Accepter un token sans vérifier l'allowance.** Total supérieur à `max_amount` ou session différente : le refus doit venir du marchand avant l'appel au PSP.
- **Supposer qu'un token `one_time` supporte la capture différée et partielle.** C'est une question de PSP, à valider avant de garder la capture à l'expédition.
- **Afficher du markdown marchand sans neutraliser le HTML.** La spécification partage la responsabilité : le serveur rejette le HTML brut, l'agent le neutralise.
- **Lire le product feed comme une promesse de prix.** Le feed sert à la découverte ; seule la session engage.
- **Mettre de la logique métier dans l'adaptateur ACP.** La seconde intégration (UCP) la dupliquera, et les deux divergeront.
- **Construire sur les statuts non documentés.** `pending_approval` ou `complete_in_progress` existent dans le schéma 2026-04-17, mais leur sémantique n'est pas encore fixée par une RFC.

## Questions d'architecte

1. **Où vit l'état du panier quand l'achat passe par ACP ?** Chez le marchand, dans la checkout session ; l'agent n'en garde qu'une copie d'affichage.
2. **Comment garantir qu'un retry du complete ne crée pas deux commandes ?** Par une saga identifiée par la session, indépendante de l'`Idempotency-Key` HTTP, et par un idempotency store écrit dans la même transaction que l'opération.
3. **Qui porte le risque de fraude et de litige ?** Le marchand, merchant of record, avec son PSP. L'agent fournit des signaux de risque, pas une garantie.
4. **La confirmation sur la surface de l'agent suffit-elle comme approval ?** Pour un panier courant, avec un agent authentifié et un token borné, souvent oui. Pour un montant élevé ou une catégorie réglementée, il faut un accord complémentaire, tracé dans un ADR.
5. **Faut-il choisir entre ACP et UCP ?** Pas si le cœur de checkout est propre : deux adaptateurs fins coûtent moins cher qu'un pari sur le gagnant.
6. **Comment suivre une spécification en beta ?** Supporter explicitement une ou deux versions datées, tester les changements cassants signalés dans le changelog, et refuser les autres versions avec la liste de celles acceptées.

## Voir aussi

- [UCP](ucp.md) : le protocole concurrent, co-développé notamment par Google et Shopify.
- [A2A (Agent2Agent)](a2a.md) : déléguer une mission entière plutôt qu'un checkout.
- [Interfaces agent-ready](interfaces-agent-ready.md) : `place_order`, `cartVersion` et l'approval en deux appels.
- [Intégrer un MCP server aux systèmes existants](integration-mcp-server.md) : l'orchestrator et l'idempotency store.
- [Checkout saga](../cas-usage-ecommerce/checkout-saga.md) : la saga que le complete déclenche.
- [Sécurité et contenu non fiable (e-commerce)](../cas-usage-ecommerce/securite.md) : scopes, approval et contenu tiers.
- [Architecture C4 du cas e-commerce](../cas-usage-ecommerce/architecture.md)
- [Architecture hexagonale](../conception/architecture-hexagonale.md) : ports et adaptateurs.
- [Outbox et idempotence](../conception/outbox-idempotence.md)
- [Identité des agents et délégation](../securite-identite/identite-agents-delegation.md) : token exchange et accord hors du modèle.
- [ADR-003 : approval hors du modèle](../portfolio/adr-003-approval-hors-modele.md)

## Sources

- [Dépôt de la spécification ACP](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol) : README, RFC (agentic checkout, delegate payment, payment handlers, capability negotiation, extensions, discount, product feeds, intent traces, discovery, cart), changelogs 2025-09-29 à 2026-04-17 et non publié.
- [Gouvernance d'ACP](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/main/docs/governance.md)
- [Binding MCP d'ACP](https://github.com/agentic-commerce-protocol/agentic-commerce-protocol/blob/main/docs/mcp-binding.md)
- [Stripe et OpenAI : Instant Checkout et ACP (Stripe newsroom)](https://stripe.com/newsroom/news/stripe-openai-instant-checkout)
- [Buy it in ChatGPT (OpenAI)](https://openai.com/index/buy-it-in-chatgpt/)
- [ACP dans la documentation Stripe](https://docs.stripe.com/agentic-commerce/protocols/acp)
- [OpenAI Commerce : key concepts](https://developers.openai.com/commerce/guides/key-concepts) et [spécification du paiement](https://developers.openai.com/commerce/specs/payment)
- [Dépôt de la spécification UCP](https://github.com/Universal-Commerce-Protocol/ucp) : pour la comparaison.
