# Rendre un agent IA rejouable : le test par simulation déterministe appliqué à l'agentique

*21 novembre 2026 · sujets 14 (évals) et 15 (observabilité) de la [carte](../carte-des-sujets.md), cas d'usage [voyage](../cas-usage-voyage.md)*

Un agent IA qui réserve, paie ou modifie un dossier client ne peut pas être fiable tant que ses échecs restent impossibles à rejouer. Le test par simulation déterministe, conçu pour les bases de données distribuées, offre la discipline qui manque aujourd'hui à l'agentique.

## Le bug qu'on ne peut pas rejouer

Tout ingénieur de systèmes distribués connaît ce moment. Un incident survient en production, on relance le même scénario, et tout fonctionne. Le bug dépendait d'un message arrivé une milliseconde trop tard, d'un thread passé avant un autre, d'une pause du ramasse-miettes. Sans reproduction, il n'y a ni diagnostic ni correction fiable.

Les agents IA aggravent ce problème. À l'imprévisibilité habituelle du réseau et du temps, ils ajoutent un composant central qui ne répond jamais deux fois de la même manière : le modèle de langage. Quand un agent crée deux réservations au lieu d'une, la question « pourquoi ? » reste souvent sans réponse. Cet essai défend une idée simple : un agent qu'on ne peut pas rejouer n'est pas un agent qu'on peut mettre en production sur des transactions réelles.

## Ce que propose la simulation déterministe

Le principe tient en une phrase : on fait tourner tout le système dans un monde simulé où rien n'avance seul. Dans son article de novembre 2026, Unmesh Joshi (Thoughtworks) décrit un cluster entier exécuté sur un seul thread, face à une horloge, un réseau et un disque simulés. C'est le test qui décide quand chaque composant progresse.

Quatre mécanismes rendent chaque exécution reproductible :

- **Le temps est un compteur.** Les timeouts se mesurent en « ticks », pas en secondes réelles.
- **Le réseau est simulé.** Chaque message a un tick de livraison ; le test peut le retarder, le perdre ou couper un lien.
- **Le disque est simulé.** Une écriture n'est durable qu'après `sync()`, et un crash ramène le fichier à son dernier état durable.
- **Le hasard part d'une graine.** Les pannes sont tirées par un générateur initialisé par un nombre. La même graine produit les mêmes pannes et le même résultat.

Comme rien n'attend le temps réel, des heures de fonctionnement se jouent en quelques secondes. FoundationDB a ouvert la voie, TigerBeetle l'a reprise, et Antithesis la propose sous forme d'hyperviseur commercial pour les systèmes qu'on ne peut pas réécrire.

Le prix est clair : selon Joshi, cette approche ne s'ajoute pas après coup. Le cœur du code doit être conçu dès le départ derrière des interfaces `Clock`, `Network` et `FileIO`, avec une version réelle et une version simulée.

## Un agent est un système distribué imprévisible

On présente souvent un agent comme un programme intelligent. Pour un architecte, c'est d'abord un système distribué : une boucle d'orchestration qui appelle un modèle distant, puis des outils distants, sous des contraintes de temps.

Chaque maillon apporte sa part d'imprévisibilité :

- **Le modèle** produit une réponse différente à chaque appel, même avec le même prompt.
- **Les outils** (recherche de vols, tarification, création de dossier, paiement) peuvent être lents, en panne ou renvoyer des données déjà périmées.
- **Le temps** compte : un tarif expire, un timeout déclenche un retry pendant que l'appel initial finit par aboutir.
- **L'ordre** varie quand l'agent lance plusieurs appels d'outils en parallèle.

Ce sont exactement les « pannes grises » que décrit Joshi : latences, réponses partielles, liens asymétriques. Elles ne font pas tomber le système. Elles le font se tromper en silence, par exemple en confirmant une réservation sur un prix qui n'existe plus.

## Transposer la méthode à l'agent

La transposition est directe : chaque source d'imprévisibilité de l'agent devient une interface, avec une implémentation réelle et une implémentation simulée. Le cœur d'orchestration, lui, ne parle jamais directement au monde extérieur.

```mermaid
flowchart TB
    core["Cœur d'orchestration de l'agent<br/><i>Un seul fil, aucun appel direct au monde extérieur</i>"]
    llm["LlmClient<br/>Prod : vrai modèle<br/>Test : rejoueur"]
    tools["ToolGateway<br/>Prod : vraies API<br/>Test : pannes semées"]
    clock["Clock<br/>Prod : horloge réelle<br/>Test : ticks"]
    rnd["Random<br/>Prod : aléa réel<br/>Test : graine fixe"]
    sim["Banc de simulation : pilote les versions de test<br/><i>Une graine = un scénario rejouable · journal par tick · vérification des invariants</i>"]
    core --> llm & tools & clock & rnd
    sim -.-> llm & tools & clock & rnd
```

En production, le cœur reçoit les vraies implémentations ; en test, le banc de simulation lui branche les versions contrôlées.

- **`LlmClient`.** En test, un rejoueur sert des réponses enregistrées lors d'exécutions réelles, ou un faux modèle scripté pour forcer un cas limite. Le modèle devient ainsi un fournisseur de données comme un autre.
- **`ToolGateway`.** Les outils simulés injectent des pannes tirées depuis la graine : timeout, erreur serveur, réponse partielle, tarif qui change entre deux appels.
- **`Clock`.** Le temps simulé permet de tester en quelques millisecondes « l'offre expire pendant que l'agent réfléchit ».
- **`Random`.** Tout tirage, y compris l'ordre des appels parallèles, part de la même graine.

On lance ensuite des milliers de graines. Chacune produit une combinaison différente de pannes. Si une graine échoue, on la relance et on obtient exactement le même déroulé, étape par étape. Le journal horodaté par tick (prompt, réponse, appel d'outil, panne injectée) sert à la fois au diagnostic, à l'audit et, comme le suggère Joshi, à l'analyse de l'échec par un LLM.

Côté Java, les pièges qu'il liste valent aussi pour un orchestrateur d'agent : un `Instant.now()` caché, un `Random` sans graine, l'ordre d'itération d'une `HashMap`, un thread lancé dans un handler. Des règles ArchUnit peuvent les interdire dans le cœur.

## Vérifier des invariants, pas des réponses

On ne peut pas tester un agent en comparant son texte mot à mot : la formulation change d'une version du modèle à l'autre. On vérifie plutôt des règles qui doivent tenir quelle que soit la graine, comme Joshi vérifie qu'un historique client reste linéarisable.

| Invariant | Ce qu'il empêche |
| --- | --- |
| Une demande produit au plus une réservation | Le double dossier après un retry sur timeout |
| Pas de confirmation sans paiement validé | Le billet émis sur un paiement en échec |
| Le prix confirmé est le prix encore valide | La vente sur un tarif expiré pendant la réflexion de l'agent |
| Aucune action sensible sans accord de l'utilisateur | L'annulation ou le changement fait à l'insu du client |
| L'agent termine toujours | La boucle infinie : il réussit, échoue proprement ou passe la main à un humain |

Le dernier invariant correspond à la vérification de vivacité de l'article : après avoir rétabli le réseau, le système doit converger en un nombre borné de ticks.

Un scénario concret montre l'intérêt. Graine 4217 : l'utilisateur demande un Paris–Tunis pour vendredi. L'outil de tarification répond, puis la création de dossier tombe en timeout et l'agent retente. Sans idempotence, deux dossiers existent. En production, ce bug n'apparaît qu'une fois de temps en temps ; en simulation, il apparaît à chaque exécution de la graine 4217, jusqu'à sa correction.

## Ce que la simulation ne teste pas

La simulation rend le test déterministe, pas le modèle. Rejouer une réponse enregistrée prouve que l'orchestration la traite correctement, pas que le modèle aurait choisi le bon vol. La qualité du raisonnement relève d'une autre discipline : les evals, des jeux de cas notés exécutés contre le vrai modèle.

Les deux approches se complètent. La simulation teste la robustesse de l'orchestration face aux pannes. Les evals mesurent la qualité des décisions du modèle. Un changement de modèle passe par les evals ; un changement d'orchestration passe par des milliers de graines.

D'autres limites de l'article se transposent aussi :

- **Le coût initial.** Un agent déjà construit autour d'appels HTTP directs et de threads devra être restructuré.
- **La fidélité de la simulation.** Un faux outil ne reproduit que les pannes qu'on a imaginées. Les journaux de production doivent nourrir le catalogue de pannes simulées.
- **Le non-déterminisme caché.** Une seule dépendance qui lit l'horloge système suffit à casser le rejeu, d'où l'intérêt des règles d'architecture automatisées.

## Conclusion : une posture d'architecte

Pour un assistant IA qui agit sur des transactions réelles, la fiabilité se conçoit dès le départ, comme dans les systèmes distribués critiques. La leçon de FoundationDB et de TigerBeetle s'applique telle quelle : on rend remplaçable tout ce qui est imprévisible, pour que chaque échec puisse être rejoué.

Concrètement, l'architecte sépare deux choses. D'un côté, un cœur d'orchestration déterministe, testé en simulation avec des pannes semées et des invariants métier. De l'autre, un modèle évalué par des evals. Le résultat est un agent dont les échecs sont reproductibles, auditables et corrigeables, plutôt qu'un agent dont on espère qu'il se comportera bien.

## Sources

- [Deterministic Simulation Testing](https://martinfowler.com/articles/deterministic-simulation-testing.html), Unmesh Joshi, martinfowler.com, 17 novembre 2026
