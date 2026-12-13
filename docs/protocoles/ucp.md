---
title: UCP (Universal Commerce Protocol)
sidebar_label: UCP (Universal Commerce Protocol)
sidebar_position: 4
description: "Protocole ouvert qui permet à un agent ou une app d'acheter chez n'importe quel marchand sans intégration dédiée : découverte par profil, capabilities négociées, checkout, paiement séparé des rails."
---

# UCP (Universal Commerce Protocol)

UCP (Universal Commerce Protocol) est un standard ouvert qui définit comment une platform (un agent, une app) découvre ce qu'un marchand sait faire, puis cherche, prépare un panier, passe commande et suit la commande chez lui, sans intégration écrite pour ce marchand.

:::tip En bref
- **Problème** : N agents × M marchands = N × M intégrations. UCP remplace ce produit par un contrat commun, publié une fois par chaque partie.
- **Découverte** : le marchand publie un profil sur `/.well-known/ucp` ; la platform envoie l'URL de son propre profil à chaque requête. Le marchand calcule l'intersection des capabilities et l'annonce dans chaque réponse.
- **Briques** : des capabilities (catalog, cart, checkout, order, identity linking) et des extensions (fulfillment, discount, buyer consent, AP2 mandate…), versionnées par date.
- **Transports** : le même contrat existe en REST, MCP, A2A et embedded.
- **Paiement** : séparé des rails. Les payment handlers sont des spécifications ; la platform obtient un token auprès d'un credential provider, le marchand débite par son PSP.
- **Humain** : sans extension AP2, le buyer finalise dans une trusted UI. Le statut `requires_escalation` et le `continue_url` organisent la reprise par l'humain.
:::

## Problème traité

Un agent d'achat qui veut commander chez cent marchands doit aujourd'hui apprendre cent API de panier et de paiement, ou piloter cent sites web conçus pour des humains. Un marchand qui veut être accessible depuis dix assistants doit écrire dix intégrations. Le coût croît comme N × M, et chaque intégration a ses propres règles d'erreur, de paiement et de confirmation.

UCP traite ce problème de la même façon que MCP l'a fait pour les outils : un contrat commun, publié par chaque partie, que l'autre découvre au moment de l'appel. Le marchand déclare une fois ce qu'il sait faire ; toute platform compatible peut l'utiliser. La différence avec MCP : UCP fixe aussi la **sémantique métier** (ce qu'est un checkout, ses statuts, ses erreurs, la façon de payer), pas seulement le mécanisme d'appel.

## Origine et état du protocole

État observé dans le dépôt de la spécification, le 11 décembre 2026.

- **Nature** : spécification ouverte, sous licence Apache 2.0, organisée en services (`dev.ucp.shopping`, `dev.ucp.common`), capabilities et extensions décrits par des JSON Schemas.
- **Gouvernance** : un Governing Council (Google et Shopify comme membres permanents, Stripe depuis avril 2026), un Tech Council, et des conseils techniques par domaine (Payments, Lodging, Food). Le namespace `dev.ucp.*` est réservé à ces conseils ; tout éditeur publie ses propres extensions sous son domaine.
- **Releases** : versions datées. Première release le 11 janvier 2026, dernière release publiée le 25 août 2026 (`2026-08-25`). À vérifier : une release postérieure peut exister.
- **Périmètre de la release 2026-08-25** : catalog, cart, checkout, order, identity linking, location, permalink, embedded protocol, et les extensions de paiement (AP2 mandate, authentication, split payments, terms).
- **En brouillon sur la branche principale** : les verticales Lodging (booking d'hôtel, septembre 2026) et Food (commande de repas, novembre 2026), et la capability `ask` (questions en langage naturel sur le marchand). Leur statut est à vérifier au moment de la lecture.
- **Adoption** : le site du projet liste des co-développeurs et des soutiens parmi les marchands, plateformes et acteurs du paiement. Le niveau réel de déploiement en production est **à vérifier** : la liste de soutiens ne dit pas qui expose UCP aujourd'hui, ni pour quelles capabilities.

## Les acteurs

La spécification nomme les rôles par le **sens du flux de capabilities**, pas par le secteur : celui qui consomme est la platform, celui qui expose est le business. Un même système peut tenir les deux rôles, par exemple un marchand qui achète à un fournisseur.

| Rôle (terme de la spec) | Ce qu'il fait | Exemples |
| --- | --- | --- |
| **Platform** | Découvre les capabilities du marchand et les invoque au nom de son principal (un utilisateur, un process, un autre système). | Assistant d'achat IA, super app, moteur de recherche, système d'achats B2B. |
| **Business** | Publie son profil, expose ses capabilities, traite les sessions. En transaction, il reste **merchant of record** : il porte la responsabilité financière de la vente. | Retailer, compagnie aérienne, chaîne d'hôtels, distributeur. |
| **Credential Provider (CP)** | Authentifie l'utilisateur, émet des tokens de paiement, garde les données sensibles (moyens de paiement, adresses) hors des autres parties. | Wallets, identity providers. |
| **Payment Service Provider (PSP)** | Autorise et capture les paiements pour le marchand. | Le PSP habituel du marchand. |
| **Payment handler** | **Une spécification, pas un acteur** : elle décrit comment acquérir et traiter un instrument de paiement donné. Écrite par le fournisseur du moyen de paiement, configurée par le marchand, exécutée par la platform. | Un handler de wallet, de tokenisation par le PSP, de credential chiffré. |
| **Buyer** | La personne qui achète. C'est elle que la platform représente, et elle qui reprend la main lors d'une escalade. | Le client final. |

Dans le transport embedded, la platform devient un **host** : elle affiche l'interface de checkout du marchand dans une iframe ou une webview, et peut prendre en charge certaines actions natives (choix d'adresse, paiement).

[![Diagramme dynamique en style séquence entre quatre systèmes : le credential provider (externe : wallet, tokenisation), la platform (agent, app, super app), le business (merchant of record) et le PSP (externe : autorise, débite). Groupe découverte et négociation, étapes 1 à 6 : 1. la platform lit le profil /.well-known/ucp du business (mis en cache) ; 2. le business renvoie services, capabilities, payment handlers et clés ; 3. la platform crée un checkout en envoyant l'URL de son propre profil dans l'en-tête UCP-Agent ; 4. le business récupère le profil de la platform ; 5. il calcule l'intersection (nom, version, extensions) ; 6. il répond avec le checkout et les capabilities actives. Groupe paiement, étapes 7 à 11 : 7. la platform exécute le payment handler auprès du credential provider ; 8. elle reçoit un token opaque ; 9. elle appelle complete checkout avec le token ou un mandat ; 10. le business débite via son PSP ; 11. il renvoie completed avec la commande.](/img/schemas/ucp-acteurs.drawio.svg)](pathname:///img/schemas/ucp-acteurs.drawio.svg)

*Diagramme dynamique C4 : découverte et négociation d'abord, paiement ensuite ; la platform transporte un token, jamais la carte.*

## Découverte et négociation

### Deux profils

Chaque partie publie un profil : un document JSON qui déclare la version du protocole, les services (et leurs transports), les capabilities, les payment handlers, et un jeu de clés publiques (JWK Set).

- **Le profil du business** est servi sur `/.well-known/ucp`. La platform peut le lire avant d'agir et le met en cache.
- **Le profil de la platform** est servi à une URL qu'elle choisit, et qu'elle annonce **dans chaque requête** : en-tête `UCP-Agent` en REST, champ `meta` en MCP.

Le même document sert à la négociation et à l'authentification : les clés qui vérifient les signatures sont dans le profil. La conséquence est un **onboarding sans permission préalable** : une platform inconnue peut appeler un marchand dès que son profil est joignable et ses requêtes signées. Le marchand reste libre d'exiger plus (API key, OAuth, mTLS, liste de platforms approuvées).

### Le marchand choisit

La négociation est **server-selects** : le business calcule l'ensemble actif.

1. **Intersection par nom** : seules les capabilities déclarées des deux côtés restent candidates.
2. **Choix de version** : pour chaque capability, la version la plus récente présente des deux côtés ; sans version commune, la capability sort.
3. **Élagage des extensions** : une extension dont aucun parent n'est actif est retirée, et l'élagage se répète jusqu'à stabilité.

Le business renvoie l'ensemble actif **dans chaque réponse**. La platform sait ainsi, à chaque échange, quelles règles s'appliquent. Si l'intersection est vide, le business répond `capabilities_incompatible` avec, si possible, un `continue_url` vers son site web : le parcours se dégrade vers l'expérience classique au lieu d'échouer.

### Ce que le marchand publie

Extrait raccourci d'un profil business (les champs `spec` et `schema`, obligatoires, sont retirés) :

```json
"capabilities": {
  "dev.ucp.shopping.checkout":    [{ "version": "2026-08-25" }],
  "dev.ucp.shopping.fulfillment": [{ "version": "2026-08-25", "extends": "dev.ucp.shopping.checkout" }],
  "dev.ucp.shopping.discount":    [{ "version": "2026-08-25", "extends": ["dev.ucp.shopping.checkout", "dev.ucp.shopping.cart"] }]
},
"payment_handlers": {
  "com.example.processor_tokenizer": [{ "id": "processor_tokenizer", "version": "2026-08-25" }]
}
```

Trois décisions se lisent dans ces lignes :

- **Chaque entrée est un engagement public.** Une platform inconnue peut l'utiliser sans prévenir. Publier `checkout` sans savoir gérer `requires_escalation` ou l'idempotence revient à ouvrir la commande à tous les agents du marché sans garde-fou.
- **Une extension dépend de son parent.** `fulfillment` n'a pas de sens sans `checkout` : si la platform ne parle pas `checkout`, l'extension disparaît. Le marchand peut donc publier une extension sans craindre qu'elle soit activée seule.
- **Les payment handlers sont listés à part.** Le marchand choisit quels moyens de paiement il expose aux agents, indépendamment des capabilities. Il filtre ensuite cette liste par checkout (un paiement fractionné retiré pour un abonnement, un moyen régional selon l'adresse).

### Namespaces et provenance

Chaque nom est en reverse-domain : `dev.ucp.shopping.checkout` relève de ucp.dev, `com.example.loyalty` de example.com. L'URL du schéma d'une capability doit venir du domaine qui correspond à son namespace ; la platform rejette une capability qui viole cette règle. Cela garantit la **provenance** du nom, pas la confiance dans son contenu : supporter une extension tierce reste une décision.

## Capabilities et extensions

| Capability | Rôle | Remarque d'architecture |
| --- | --- | --- |
| `dev.ucp.shopping.catalog.search`, `.lookup` | Chercher dans le catalogue, lire un produit ou une variante par identifiant. | Lecture seule ; signatures optionnelles. |
| `dev.ucp.shopping.cart` | Construire un panier avant l'intention d'achat. | Pas de paiement ni de statut ; un checkout peut être créé depuis un `cart_id`, et la conversion est idempotente : un seul checkout actif par panier. |
| `dev.ucp.shopping.checkout` | Créer, mettre à jour, finaliser ou annuler une checkout session. | Le cœur du protocole : statuts, messages typés, `continue_url`, idempotence. |
| `dev.ucp.shopping.order` | Suivre la commande après l'achat : lignes, expéditions, ajustements (retours, remboursements). | Le marchand pousse les événements par **webhooks signés** vers une URL fournie par la platform. |
| `dev.ucp.common.identity_linking` | Lier le compte du buyer chez le marchand, par OAuth 2.0. | Fait passer d'un accès « agent authentifié » (checkout invité) à un accès « utilisateur authentifié » (adresses enregistrées, historique, prix personnalisés). |
| `dev.ucp.common.location.*`, `dev.ucp.shopping.permalink` | Magasins et points de retrait ; liens vers un panier ou un produit pré-rempli. | Utiles à l'omnicanal et au retour vers le site. |

| Extension | Étend | Rôle |
| --- | --- | --- |
| `dev.ucp.shopping.fulfillment` | checkout | Options de livraison et de retrait. |
| `dev.ucp.shopping.discount` | checkout, cart | Codes promo et remises. |
| `dev.ucp.shopping.buyer_consent` | checkout, cart | Consentements du buyer (marketing, analytics, partage de données), avec leur source. |
| `dev.ucp.common.loyalty` | checkout, cart, catalog | Avantages et points de fidélité. |
| `dev.ucp.common.payment.authentication` | checkout | Collecte de données de l'appareil et challenge 3DS côté navigateur. |
| `dev.ucp.common.payment.ap2_mandate` | checkout | Autorisation non répudiable pour l'achat autonome. |
| `dev.ucp.common.payment.split_payments`, `.terms` | checkout | Paiement sur plusieurs instruments ; acomptes, échéances. |

Un éditeur peut publier ses propres capabilities ou extensions sous son domaine (`com.acme.*`) ; elles ne s'activent que si les deux parties les déclarent.

## Versionnement

- **Format** : une date, `YYYY-MM-DD`. Une release est un **snapshot cohérent** : services, transports, capabilities, extensions et schémas partagés d'une même date fonctionnent ensemble.
- **Version du protocole** : le profil déclare une version ; la correspondance est **exacte**. Un marchand qui sert plusieurs versions publie un profil complet par version, référencé dans `supported_versions`. La spec ne fixe aucun calendrier de dépréciation : c'est une politique du marchand.
- **Version des capabilities** : négociée capability par capability, à l'intérieur du profil choisi. Les extensions tierces et les payment handlers suivent le rythme de leurs auteurs.
- **Compatibilité** : une release publiée peut recevoir des ajouts rétrocompatibles approuvés. Un changement cassant est annoncé deux semaines avant fusion, sauf correctif de sécurité.

**Conséquence pour l'architecte** : supporter une version, c'est opérer un profil complet et ses schémas. Le nombre de versions servies en parallèle est un coût d'exploitation à décider, comme pour une API publique.

## Transports

Un service déclare un ou plusieurs transports ; la platform choisit celui qui lui convient. Le contrat métier est le même partout.

| Transport | Format de description | Pour qui | Point d'attention |
| --- | --- | --- | --- |
| **REST** | OpenAPI | Intégrations serveur à serveur. | Le transport de référence ; signatures HTTP (RFC 9421) et en-tête `Idempotency-Key`. |
| **MCP** | OpenRPC | Agents qui parlent MCP. | Les opérations deviennent des tools (`create_checkout`…) ; le résultat est dans `structuredContent`. MCP en Streamable HTTP, pour signer comme en REST. |
| **A2A** | Agent Card | Platforms qui délèguent à un agent du marchand. | Le marchand expose un agent A2A qui porte UCP comme extension A2A ; l'Agent Card est déclarée dans le profil. |
| **Embedded** | OpenRPC (messages JSON-RPC) | Hosts qui affichent le checkout du marchand. | L'UI reste celle du marchand, dans une iframe ou une webview ; démarrage par le `continue_url`. |

Le choix du transport n'est pas un choix de fonctionnalité : c'est un choix d'intégration et de surface d'attaque. Chaque transport ouvert est une façade de plus à sécuriser et à tester.

## Le cycle d'une checkout session

La checkout session est l'objet central. Le business fixe le statut ; la platform lit les messages pour savoir quoi faire ensuite.

| Statut | Sens | Ce que fait la platform |
| --- | --- | --- |
| `incomplete` | Il manque des informations, ou une erreur est à corriger. | Lit `messages`, corrige par Update Checkout. |
| `requires_escalation` | Le marchand a besoin d'une information ou d'une décision que l'API ne recueille pas. | Résout d'abord les erreurs `recoverable`, puis passe la main au buyer par `continue_url`. |
| `ready_for_complete` | Tout est collecté, aucune action en attente. | Peut appeler Complete Checkout. |
| `complete_in_progress` | La finalisation est acceptée et en cours de traitement. | Lit l'état par Get Checkout ; ni update ni nouveau complete. |
| `completed` | Commande passée ; l'objet `order` est présent. | Terminé : la session est immuable. |
| `canceled` | Session invalide ou expirée. | Recrée une session si besoin. |

Quatre règles de la spec structurent l'architecture :

- **Update Checkout remplace la session entière** : la platform renvoie l'objet complet, pas un delta.
- **Complete Checkout est une commande, pas une mise à jour** : elle finalise sans changer les termes. Tout changement de prix, de lignes ou d'adresse passe par un update avant. L'acte de commander ne peut donc pas modifier ce que le buyer a accepté.
- **La logique du checkout doit être déterministe** côté marchand.
- **La réponse du business fait foi** : la platform ne déduit jamais le succès d'une étape externe (un challenge 3DS terminé, une page fermée) ; elle relit la session.

[![Machine à états d'une checkout session : incomplete passe à ready_for_complete quand les informations sont complètes ; depuis ready_for_complete, Complete Checkout, appelé après accord du buyer dans une trusted UI ou par mandat AP2, mène à completed en synchrone ou à complete_in_progress en asynchrone ; requires_escalation est atteint depuis incomplete (requires_buyer_input), depuis Complete Checkout (requires_buyer_review) ou depuis complete_in_progress ; depuis requires_escalation, le buyer finit sur l'UI du business ouverte par continue_url, et la commande passe à completed ; canceled est possible depuis tout état actif](/img/schemas/ucp-checkout.drawio.svg)](pathname:///img/schemas/ucp-checkout.drawio.svg)

*Deux chemins vers `completed` : la platform finalise après accord du buyer, ou le buyer finit lui-même sur l'UI du marchand.*

### Erreurs typées

Chaque message d'erreur porte un `code`, une `severity` et, si possible, un `path` vers le champ concerné. La severity prescrit l'action :

| Severity | Sens | Action de la platform |
| --- | --- | --- |
| `recoverable` | La platform peut corriger dans l'API. | Modifier les entrées, renvoyer un update. |
| `requires_buyer_input` | Le marchand a besoin d'une information que son API ne sait pas collecter (un créneau de livraison, par exemple). | Handoff par `continue_url`. |
| `requires_buyer_review` | Tout est prêt, mais une règle impose une revue par le buyer (commande de forte valeur, premier achat). | Handoff par `continue_url`. |
| `unrecoverable` | Aucune ressource sur laquelle agir. | Nouvelle session, ou handoff. |

Les codes standard (`out_of_stock`, `item_unavailable`, `address_undeliverable`, `payment_failed`, `eligibility_invalid`) appellent un traitement spécifique côté platform, pas un message générique. Le texte `content` d'un message s'adresse à un humain : il n'est jamais l'entrée d'une correction automatique.

## Le paiement, séparé des rails

UCP sépare **ce qui est accepté** (les instruments) de **la façon de les traiter** (les payment handlers). L'objectif est de casser un second produit N × M : platforms × marchands × fournisseurs de paiement.

Le modèle repose sur trois relations de confiance :

| Relation | Nature |
| --- | --- |
| Business ↔ fournisseur de paiement | Contrat et clés existants : rien ne change pour le marchand. |
| Platform ↔ fournisseur de paiement | La platform utilise l'interface du fournisseur (iframe, API) pour obtenir un token ; elle ne possède pas les fonds. |
| Platform ↔ Business | La platform transmet le résultat (token ou mandat) au marchand, qui finalise. |

Le cycle de paiement suit trois étapes : **négociation** (le marchand annonce ses handlers, filtrés selon le panier), **acquisition** (la platform exécute le handler auprès du credential provider et reçoit un token ou un payload chiffré), **completion** (la platform envoie l'instrument au marchand, qui débite par son PSP).

Règles qui bornent le périmètre PCI DSS :

- les credentials circulent **dans un seul sens**, de la platform vers le marchand ; le marchand ne les renvoie jamais ;
- la platform manipule des tokens, des payloads chiffrés ou des mandats, jamais un numéro de carte ;
- chaque instrument désigne son handler, pour que le marchand sache quelle clé utiliser.

### AP2 et les mandats

Sans extension, la spec est explicite : **le checkout doit être finalisé par l'utilisateur dans une trusted UI**. L'agent peut remplir le panier et choisir une adresse, mais il passe la main à une interface déterministe pour la revue et le clic final.

L'extension `dev.ucp.common.payment.ap2_mandate` est le seul chemin prévu vers l'achat autonome. Elle s'appuie sur AP2 (Agent Payments Protocol), un protocole de paiement agentique fondé sur des verifiable digital credentials :

1. le marchand **signe l'état du checkout** dans ses réponses (prix, lignes) ;
2. après consentement de l'utilisateur, la platform produit deux mandats : un **checkout mandate** qui contient l'empreinte de cet état, et un **payment mandate** qui porte l'autorisation de paiement ;
3. au complete, le marchand vérifie le premier, le fournisseur de paiement vérifie le second.

Une fois l'extension négociée, la session est **verrouillée** : aucune des deux parties ne peut revenir à un checkout non protégé. Le mandat est lié à un état précis du checkout : un prix modifié invalide l'autorisation.

## Quand l'humain reprend la main

UCP traite la reprise par l'humain comme un état du protocole, pas comme une exception.

| Situation | Mécanisme | Qui affiche l'interface |
| --- | --- | --- |
| Revue et clic final, cas nominal | Trusted UI de la platform, avant Complete Checkout | La platform |
| Information que l'API ne recueille pas | `requires_escalation` + `requires_buyer_input` + `continue_url` | Le marchand |
| Revue imposée par une règle du marchand | `requires_escalation` + `requires_buyer_review` + `continue_url` | Le marchand |
| Action impossible pendant le traitement (challenge non abouti) | Fallback de l'action, sinon handoff par `continue_url` | Le marchand |
| Négociation impossible | Réponse d'erreur avec `continue_url` vers le site | Le marchand |
| Achat autonome | Mandats AP2 signés par l'utilisateur | Aucune au moment de l'achat : le consentement est porté par le mandat |

Le `continue_url` est une URL HTTPS absolue qui **conserve l'état** du checkout. Le marchand doit le fournir en `requires_escalation`, et devrait le fournir dans tout état non terminal. La forme recommandée est opaque, adossée à l'état serveur et à la durée de vie de la session.

`requires_buyer_review` est l'outil du marchand pour garder la main : il peut **exiger** que le buyer valide lui-même sur son interface, quel que soit le niveau de confiance de la platform.

## Identité, signatures et idempotence

### Trois niveaux d'accès

| Niveau | Authentification | Exemple |
| --- | --- | --- |
| Public | Aucune | Parcourir le catalogue public. |
| Agent authentifié | Credentials de la platform | Checkout invité, création de panier. |
| Utilisateur authentifié | Credentials de la platform + token de l'utilisateur obtenu par identity linking (OAuth 2.0) | Adresses enregistrées, historique, prix personnalisés. |

L'identity linking enrichit l'expérience, il ne conditionne pas les capabilities. Le checkout définit un scope pour l'accès utilisateur : `dev.ucp.shopping.checkout:manage`.

### Authentifier la platform

Le marchand accepte des signatures HTTP (RFC 9421), OAuth 2.0, des API keys ou mTLS. Seules les signatures permettent l'onboarding sans échange préalable : la clé est dans le profil. Quel que soit le mécanisme, l'identité authentifiée doit correspondre au profil annoncé dans `UCP-Agent` ; une incohérence est rejetée.

- Les **webhooks** du marchand vers la platform **doivent** être signés.
- Les réponses de paiement et de finalisation **devraient** l'être.
- Le catalogue, le panier et les erreurs peuvent s'en passer.

### Idempotence

La protection contre le rejeu est portée par l'**idempotency key**, pas par la signature, et la clé fait partie des éléments signés.

| Règle de la spec | Conséquence |
| --- | --- |
| Clé requise sur les opérations qui changent l'état ; entropie d'au moins 128 bits. | Une clé par opération, générée par la platform. |
| Même clé, même payload : réponse mise en cache, aucun nouvel effet. | Le retry après une réponse perdue est sûr. |
| Même clé, autre payload : refus (`409` en REST). | Comparaison sur l'empreinte SHA-256 du corps. |
| Payload modifié : **nouvelle clé obligatoire**. | Changer d'adresse ou de moyen de paiement est une nouvelle opération. |
| Nouveau complete après retour à `ready_for_complete` : nouvelle clé, même si le payload est identique. | La clé identifie une tentative, pas l'intention d'achat. |
| Stockage des clés au moins 24 h, 48 h recommandées ; si le stockage échoue, refus (`503`). | L'idempotency store fait partie du chemin critique : il échoue fermé. |

### Signaux et contenu venu de l'autre partie

- Les **signals** (IP, user agent, attestations) envoyés par la platform ne doivent jamais être des déclarations du buyer : soit une observation directe, soit une attestation vérifiable par signature. Le marchand ne les conserve pas au-delà du besoin de la transaction.
- Une **Action** renvoyée par le marchand (un challenge 3DS, par exemple) ne transforme aucun champ en instruction : la platform ne charge, n'exécute ni n'affiche rien que le contrat de l'Action ne prévoit.
- Le marchand qui récupère le profil d'une platform inconnue applique des règles anti-SSRF : HTTPS seulement, aucune redirection suivie, adresses privées et de métadonnées cloud refusées, timeouts, taille de réponse bornée, cache borné.

## UCP face aux protocoles voisins

| Protocole | Ce qu'il standardise | Relation avec UCP |
| --- | --- | --- |
| **MCP** | La découverte et l'appel d'outils par un agent. | Un **transport** de UCP. UCP fixe le contenu métier des tools ; MCP ne dit rien de la sémantique d'un checkout. |
| **A2A** | La délégation d'une mission d'agent à agent. | Un **transport** de UCP : le marchand peut exposer un agent A2A qui porte les types UCP en extension. A2A apporte le dialogue ; UCP apporte le contrat commercial. |
| **AP2** | La preuve cryptographique de l'autorisation de l'utilisateur (mandats). | Une **extension** de paiement de UCP, activée par négociation. UCP organise l'achat ; AP2 prouve qui l'a autorisé, et pour quel état. |
| **[Agentic Commerce Protocol (ACP)](acp.md)** | Le checkout agentique entre un agent, un marchand et un fournisseur de paiement. | Un **protocole concurrent sur le même périmètre**, maintenu par OpenAI et Stripe, en statut beta selon son dépôt. Ses versions récentes convergent vers les mêmes notions (négociation de capabilities, payment handlers, panier, commandes, binding MCP). Les différences de détail sont à vérifier version par version ; leur comparaison fine n'est pas l'objet de cette fiche. |

**Règle de décision** : MCP et A2A répondent à « comment l'agent appelle le marchand » ; UCP répond à « que signifie acheter chez ce marchand » ; AP2 répond à « qui a autorisé ce paiement ». Un marchand qui veut être accessible depuis plusieurs écosystèmes d'assistants peut devoir exposer UCP **et** ACP : la façade décrite plus bas rend ce double coût supportable.

## Quand l'utiliser, quand l'éviter

| Utiliser UCP quand… | Éviter, ou attendre, quand… |
| --- | --- |
| Le marchand veut être achetable depuis des agents qu'il ne connaît pas encore. | Les agents sont tous internes : des tool contracts maison, plus précis, suffisent. |
| Le parcours d'achat est standard : catalogue, panier, checkout, suivi. | Le parcours est très spécifique (configuration complexe, devis négocié) et sort du modèle checkout. |
| Le marchand garde son PSP, son OMS et sa responsabilité de merchant of record. | Le marchand vend déjà via une marketplace qui expose le protocole à sa place. |
| Le paiement doit rester hors de portée de l'agent. | La verticale visée n'est qu'en brouillon (lodging, food) et les schémas peuvent encore changer. |

## Application : la plateforme e-commerce agent-ready

Le [cas e-commerce](../cas-usage-ecommerce/index.md) expose déjà des tool contracts maison (`search_products`, `set_cart_item`, `place_order`) par un MCP server, et passe commande par une [checkout saga](../cas-usage-ecommerce/checkout-saga.md) orchestrée. Exposer UCP ne remplace pas cette architecture : UCP devient une **façade de plus**, devant les mêmes services.

[![Diagramme de containers de la plateforme e-commerce. Éléments : dans le groupe des platforms externes, l'agent, l'app et le host (systèmes externes), le credential provider qui émet le token et le webhook de la platform ; dans la plateforme e-commerce, la façade UCP (profil /.well-known/ucp, négociation, signatures, idempotency store ; REST, MCP, embedded), le catalogue (search index), le cart (service existant), les checkout sessions (statuts UCP, messages, empreinte des termes), l'UI checkout du marchand, l'orchestrator (checkout saga existante), le WMS (stock), l'OMS (commandes) et l'outbox (événements de commande) ; hors de la plateforme, le PSP. Relations : l'agent appelle la façade en UCP sur MCP, l'app en UCP sur REST, le host en UCP embedded ; le host obtient le token auprès du credential provider ; la façade cherche les produits dans le catalogue, gère le panier dans le cart, crée et met à jour les checkout sessions ; les checkout sessions ouvrent l'UI checkout via continue_url et, au complete, lancent la saga de l'orchestrator avec un workflowId égal à l'id de session ; l'orchestrator réserve le stock dans le WMS, autorise le paiement chez le PSP et crée la commande dans l'OMS ; l'OMS écrit les événements dans l'outbox ; la façade lit ces événements et envoie des webhooks signés (Order) au webhook de la platform.](/img/schemas/ucp-ecommerce.drawio.svg)](pathname:///img/schemas/ucp-ecommerce.drawio.svg)

*Diagramme de containers C4 : la façade UCP traduit le protocole ; la saga, le stock, le paiement et l'OMS ne changent pas.*

### Quelles capabilities publier

Le [déploiement progressif](../cas-usage-ecommerce/index.md) du cas (recherche, puis panier, puis commande, puis retours) se traduit directement en profil :

| Étape | Capabilities et extensions | Correspondance dans le cas | Condition pour publier |
| --- | --- | --- | --- |
| 1. Recherche | `catalog.search`, `catalog.lookup` | `search_products`, search index | Le contenu du catalogue est filtré comme pour l'agent maison. |
| 2. Panier | `cart`, `discount` | `set_cart_item`, service Cart | Quotas par platform : un agent peut boucler. |
| 3. Commande | `checkout`, `fulfillment`, `buyer_consent`, payment handlers du PSP | `place_order`, checkout saga | `requires_escalation`, `continue_url` et idempotence opérationnels. |
| 4. Suivi | `order` (webhooks signés) | OMS, outbox | Une URL de webhook par platform, signatures et retries. |
| Plus tard | `identity_linking`, `loyalty`, `ap2_mandate` | Profil client, OAuth | Serveur OAuth exposé ; politique de confiance AP2 décidée. |

### Où se branche le checkout UCP

| Concept du cas actuel | Équivalent UCP | Ce qui change |
| --- | --- | --- |
| Panier versionné (`cartVersion`) | Checkout session, remplacée en entier à chaque update | La spec lue ne prévoit pas de champ de version : le marchand garde une **empreinte des termes** (lignes, total, adresse, livraison) de la dernière réponse, et la compare au complete. |
| `expectedTotal` | Totaux renvoyés par le business ; Complete Checkout ne change aucun terme | La garantie vient de la règle « complete n'est pas un update » ; avec AP2, de l'empreinte signée. |
| `PENDING_APPROVAL` puis approval sur l'app du client | Trusted UI de la platform, `requires_buyer_review` + `continue_url`, ou mandat AP2 | Le buyer est d'abord le client de la platform : le marchand ne peut pas pousser une approval sur une app qu'il ne connaît pas, sauf si le compte est lié. |
| `workflowId` = idempotency key de `place_order` | `workflowId` = **id de la checkout session** | En UCP, la clé identifie une tentative, pas l'intention. C'est la session qui porte l'intention : un seul workflow de saga par session. |
| `IN_PROGRESS` | `complete_in_progress` | Pendant la saga, aucun update ni nouveau complete n'est accepté ; la platform relit par Get Checkout. |
| `OUT_OF_STOCK`, `PAYMENT_DECLINED` | `out_of_stock`, `payment_failed` en `recoverable` | Le résultat de la saga devient un message typé ; la session revient à `incomplete`. |
| Suivi de commande, retours | Capability `order` et webhooks | Les événements sortent par l'[outbox](../conception/outbox-idempotence.md), jamais par un appel direct depuis la saga. |

La saga elle-même ne bouge pas : réservation du stock, autorisation du paiement avec le token reçu, création de la commande, compensations. Le token du credential provider remplace le `paymentMethodId` du profil client ; il n'entre jamais dans un prompt, et le PSP le traite comme un token réseau ou chiffré.

### Approval hors du modèle

La règle du blog reste vraie : [l'approval naît hors du modèle](../portfolio/adr-003-approval-hors-modele.md). UCP la déplace, et le marchand doit décider à qui il fait confiance.

| Option | Ce que le marchand vérifie | Quand la retenir |
| --- | --- | --- |
| Trusted UI de la platform | Rien de cryptographique : il fait confiance à la platform pour avoir montré le bon état au buyer. | Paniers courants, platforms connues ou signées. |
| `requires_buyer_review` + `continue_url` | Le buyer valide sur l'UI du marchand : la preuve est locale. | Forte valeur, premier achat, platform inconnue, signaux de fraude. |
| Mandat AP2 | La signature du checkout mandate sur l'empreinte de l'état ; le PSP vérifie le payment mandate. | Achat autonome assumé, avec une politique de confiance définie. |

La politique se formule en règles déterministes, côté marchand : montant, catégorie, platform reconnue ou non, compte lié ou non. Le prompt de l'agent n'y participe jamais.

### Idempotence

- L'**idempotency store** existant du MCP server sert aussi la façade UCP, avec les règles UCP : comparaison sur l'empreinte du corps, conservation au moins 24 h, refus si le store est indisponible.
- La **saga** est indexée par l'id de session, pas par la clé : un second complete avec une nouvelle clé ne lance pas une seconde saga, il trouve le workflow existant.
- Un **retry après réponse perdue** arrive avec la même clé et le même corps : la façade renvoie la réponse en cache.
- Les **webhooks d'Order** portent un identifiant d'événement stable entre retries : la platform dédoublonne, le marchand rejoue sans risque. Voir [outbox et idempotence](../conception/outbox-idempotence.md).

### Contenu non fiable

Le [risque principal du cas](../cas-usage-ecommerce/securite.md) est le contenu qu'un agent lit. UCP en ajoute de nouvelles sources, dans les deux sens.

| Source | Risque | Garde-fou |
| --- | --- | --- |
| Avis et fiches vendeurs exposés par `catalog` | Une consigne cachée détourne l'agent de la platform. | Le marchand n'expose que des champs structurés et filtre le texte libre ; côté platform, le contenu reste une donnée. |
| Profil d'une platform inconnue | Une URL de profil pointe vers le réseau interne (SSRF). | Règles de récupération de la spec : HTTPS, aucune redirection, adresses privées refusées, cache et budget bornés. |
| Signals et attribution envoyés par la platform | Valeurs déclarées pour contourner l'antifraude. | Seuls les signaux observés ou attestés par signature comptent. |
| Champs libres du checkout (adresse saisie, note de commande) | Une adresse injectée par un prompt détourne la livraison. | Validation par schéma ; adresse inconnue ou risquée : `requires_buyer_review`. |
| Extensions tierces (`com.vendor.*`) | Un schéma tiers étend le checkout avec des champs inattendus. | Liste blanche d'extensions supportées ; provenance vérifiée par le domaine. |

## Ce que l'architecte doit trancher

| Décision | Options | Critère |
| --- | --- | --- |
| Exposer UCP, ACP, ou les deux | Un protocole, les deux, ou attendre | Écosystèmes d'assistants visés ; coût d'une façade de plus. |
| Façade UCP séparée ou intégrée au MCP server | Façade dédiée devant les mêmes services, ou tools UCP ajoutés au MCP server maison | Les tools maison servent l'agent interne, les tools UCP les agents du marché : deux contrats, une seule saga. |
| Transports ouverts | REST seul, + MCP, + embedded, + A2A | Platforms visées ; chaque transport est une surface à sécuriser et à tester. |
| Onboarding des platforms | Sans permission (signatures), liste approuvée, ou mixte | Volume attendu, risque de fraude, budget de découverte. |
| Approval | Trusted UI de la platform, `requires_buyer_review` systématique ou conditionnel, AP2 | Valeur du panier, confiance dans la platform, conversion. |
| Versions servies | Une seule, ou plusieurs via `supported_versions` | Rythme des releases, nombre de platforms à garder compatibles. |
| Extensions publiées | Socle `dev.ucp.*` seulement, ou extensions tierces | Maturité, provenance, besoin métier réel. |
| Identity linking | Pas de liaison (checkout invité), ou serveur OAuth exposé | Valeur de la fidélité et des données enregistrées face au coût d'un serveur d'autorisation public. |

Ces décisions relèvent d'un ADR, dans la lignée de l'[ADR-002 sur l'exposition MCP, REST ou A2A](../portfolio/adr-002-exposition-mcp-rest-a2a.md).

## Pièges

- **Publier `checkout` avant de savoir escalader.** Sans `requires_escalation` ni `continue_url`, une commande ambiguë n'a pas d'issue propre. Publier la recherche d'abord, la commande en dernier.
- **Réutiliser l'idempotency key comme identifiant d'intention.** En UCP, un payload modifié exige une nouvelle clé. Une saga indexée par la clé démarre deux fois. Indexer la saga par l'id de session.
- **Accepter un update pendant `complete_in_progress`.** Les termes changeraient pendant la saga. La façade refuse tout update et tout nouveau complete dans cet état.
- **Laisser le complete modifier les termes.** Si un prix change entre la dernière réponse et le complete, la session revient à `incomplete` avec un message, au lieu de débiter un autre montant.
- **Confondre payment handler et fournisseur.** Le handler est une spécification ; le fournisseur est une partie avec qui le marchand a un contrat. Publier un handler, c'est s'engager à traiter ses tokens.
- **Croire qu'une platform signée est une platform de confiance.** La signature prouve l'identité du profil, pas sa probité. La politique d'approval et les quotas restent nécessaires.
- **Récupérer le profil d'une platform sans garde-fous.** L'en-tête `UCP-Agent` est une URL fournie par l'appelant : SSRF et épuisement des ressources si la récupération n'est pas bornée.
- **Traiter `content` comme une instruction.** Le texte d'un message sert à l'humain ; la correction se fonde sur `code`, `severity` et `path`.
- **Lire la liste des soutiens comme une preuve d'adoption.** Vérifier, platform par platform, quelles capabilities et quelles versions sont réellement consommées.

## Questions d'architecte

1. **Pourquoi la négociation est-elle server-selects ?** Le marchand porte la responsabilité de la vente : c'est lui qui décide des règles actives, et il les annonce dans chaque réponse.
2. **Que se passe-t-il si un agent veut finaliser seul ?** Sans AP2, le checkout est finalisé par le buyer dans une trusted UI. Avec AP2, le mandat signé par l'utilisateur porte le consentement, lié à un état précis du checkout.
3. **Comment le marchand garde-t-il la main face à une platform qu'il ne connaît pas ?** Par `requires_buyer_review` : il exige que le buyer valide sur son interface, ouverte par `continue_url`.
4. **Où vit l'intention d'achat, et où vit la tentative ?** L'intention dans la checkout session et son id, qui indexe la saga ; la tentative dans l'idempotency key, qui change dès que le payload change.
5. **Faut-il remplacer les tool contracts maison par UCP ?** Non : ils restent le contrat de l'agent interne. UCP ajoute un contrat standard pour les agents du marché, devant la même saga.
6. **UCP ou ACP ?** Les deux visent le même problème avec des notions proches. Le choix dépend des assistants où le marchand veut être présent ; une façade unique au-dessus de la saga limite le coût d'en exposer deux.

## Voir aussi

- [A2A (Agent2Agent)](a2a.md) : l'un des transports de UCP.
- [ACP (Agentic Commerce Protocol)](acp.md) : le standard concurrent d'OpenAI et Stripe, et comment exposer les deux sur un même cœur de checkout.
- [Interfaces agent-ready](interfaces-agent-ready.md) : les tool contracts maison du cas e-commerce.
- [Intégrer un MCP server aux systèmes existants](integration-mcp-server.md) : l'idempotency store et l'orchestrator réutilisés par la façade UCP.
- [Sécurité et autorisation MCP](../securite-identite/mcp-authorization.md).
- [Identité des agents et délégation](../securite-identite/identite-agents-delegation.md) : OAuth, token exchange, CIBA.
- [Outbox et idempotence](../conception/outbox-idempotence.md).
- [Prompt injection et exfiltration](../securite-identite/prompt-injection.md).
- [Cas e-commerce : checkout saga](../cas-usage-ecommerce/checkout-saga.md), [architecture C4](../cas-usage-ecommerce/architecture.md) et [sécurité](../cas-usage-ecommerce/securite.md).
- [ADR-003 : approval hors du modèle](../portfolio/adr-003-approval-hors-modele.md).
- [Références](../parcours/references.md) : liste complète des sources.

## Sources

- Spécification UCP, dépôt officiel : <https://github.com/Universal-Commerce-Protocol/ucp> (overview, checkout, cart, order, identity linking, payment, signatures, embedded protocol, versioning ; état de la branche principale au 11 décembre 2026, release `2026-08-25`).
- Documentation UCP : <https://ucp.dev> (core concepts, UCP and AP2, annonces, roadmap). Non consultée directement : contenu lu dans le dépôt qui la génère.
- Agentic Commerce Protocol, dépôt officiel : <https://github.com/agentic-commerce-protocol/agentic-commerce-protocol> (README, RFC de checkout, de négociation et de delegate payment).
- Agent Payments Protocol (AP2) : <https://ap2-protocol.org>.
- Articles de présentation, non consultés pour cette fiche (accès réseau indisponible) : [Under the hood: Universal Commerce Protocol (Google Developers Blog)](https://developers.googleblog.com/under-the-hood-universal-commerce-protocol-ucp/), [UCP (Shopify Engineering)](https://shopify.engineering/UCP).
