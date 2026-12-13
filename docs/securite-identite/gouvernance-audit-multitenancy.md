---
title: Gouvernance, audit et multi-tenancy des agents
sidebar_label: Gouvernance et audit
sidebar_position: 6
description: "Registre des agents et des outils, policy-as-code sur les tool calls, audit immuable, isolation par tenant, budgets et kill switch : le control plane des agents."
---

# Gouvernance, audit et multi-tenancy des agents

La gouvernance des agents est l'ensemble des mécanismes, hors du modèle, qui décident quels agents existent, ce qu'ils ont le droit de faire, pour quel client, dans quelles limites, et qui gardent la preuve de ce qu'ils ont fait.

:::tip En bref
- Un **registre** dit, pour chaque agent et chaque outil : son owner, ses droits, ses evals, son stade de déploiement. Ce qui n'y est pas n'est pas appelable.
- Chaque tool call passe par un **point d'application** (PEP) qui consulte une **policy-as-code** (OPA ou équivalent) : la politique est versionnée, testée et auditable, pas écrite dans le prompt.
- L'**audit** répond à « qui a fait quoi, au nom de qui, avec quelle approval, selon quelle politique » ; il est append-only, retenu selon des durées décidées, et compatible avec le RGPD.
- En **multi-tenancy**, tout est isolé par tenant : données, prompts, caches, mémoire, quotas et budget d'inférence. Le noisy neighbor se traite par des quotas, pas par l'espoir.
- L'autonomie a des **limites chiffrées** : budget de tool calls, plafonds de montant, et un kill switch à plusieurs niveaux.
:::

## Le concept

| Pièce | Rôle | Analogie en intégration classique |
| --- | --- | --- |
| Agent & tool registry | inventaire des agents et des outils, de leurs owners, droits, evals et statuts | catalogue d'API et de consumers d'une API gateway |
| Policy engine (PDP, *policy decision point*) | évalue une politique sur une requête et renvoie une décision | moteur d'autorisation externalisé |
| Tool gateway (PEP, *policy enforcement point*) | intercepte chaque tool call, applique la décision, compte, trace | API gateway |
| Quotas et budgets | plafonds de tool calls, de tokens et de montants, par tenant et par agent | rate limiting et quotas de consumer |
| Kill switch | arrêt immédiat d'un agent, d'un outil ou d'un tenant | feature flag d'urgence |
| Audit log | trace append-only des décisions et des actions | journal d'audit réglementaire |
| Tenant | client isolé de la plateforme (une entreprise, une marque) | tenant SaaS |

Ce sont les pièces du **control plane** des agents. Les agents, les modèles et les outils forment le data plane : ils exécutent ; le control plane décide et prouve.

## Le problème résolu

Un premier agent en production se gouverne à la main. Le dixième, non. Sans control plane :

- **personne ne sait quels agents existent** ni quels outils ils appellent ; un agent expérimental garde des droits d'écriture des mois après le PoC ;
- **les règles sont dans les prompts** : « ne réserve pas au-delà de 1 000 EUR » est une instruction que le modèle peut ignorer ou qu'une prompt injection peut contourner ;
- **l'audit est reconstitué à partir de logs applicatifs** dispersés, modifiables, mêlant données personnelles et traces techniques ;
- **un client voit les données d'un autre** parce qu'un cache ou un index vectoriel n'est pas cloisonné ;
- **un client consomme tout le budget d'inférence** et dégrade le service des autres ;
- **en cas d'incident**, arrêter un agent suppose un redéploiement.

Le principe directeur est celui de [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md), appliqué à l'échelle de la flotte : le modèle propose un tool call, le control plane décide s'il a lieu.

## Comment ça marche

[![Diagramme de containers C4 du control plane de gouvernance. Éléments : dans le système Control plane de gouvernance, l'agent & tool registry, le policy engine (PDP, OPA), les quotas et budgets et le kill switch ; dans le système Runtime, les agents Assistant voyage et Agent servicing, le tool gateway (PEP), les outils search_offers, create_booking et refund_booking, l'approval service (CIBA) et l'audit log (stockage objet WORM, append-only). Relations : le registry publie le bundle vers le policy engine ; chaque agent envoie ses tool calls au tool gateway ; le tool gateway demande allow / deny et les obligations au policy engine, lit le quota restant, reçoit le stop du kill switch, appelle les trois outils, déclenche l'approval service et écrit un événement dans l'audit log](/img/schemas/gouvernance-plan-controle.drawio.svg)](pathname:///img/schemas/gouvernance-plan-controle.drawio.svg)

*Diagramme de containers C4 : les agents n'appellent jamais un outil en direct ; le PEP décide avec la politique, compte avec les budgets et trace dans l'audit.*

### Le registre des agents et des outils

Le registre est la source de vérité. Il alimente la politique (sous forme de données) et l'audit (pour interpréter les identifiants).

| Fiche agent | Fiche outil |
| --- | --- |
| `agent_id`, version, workload identity | nom, version du contrat, owner |
| owner (une équipe, pas une personne seule) | effet : lecture, écriture, irréversible |
| modèle et version de prompt | scope OAuth requis |
| outils autorisés | approval requise et seuil |
| stade de déploiement | plafonds (montant, fréquence) |
| tenants autorisés | données personnelles traitées |
| dernières evals et date | systems of record touchés |
| budget par défaut | statut : actif, déprécié, retiré |

### Cycle de vie et promotion

Un agent gagne ses droits par étapes, sur preuves. Chaque promotion est une modification du registre, revue et tracée.

| Stade | Droits | Critère de passage au stade suivant |
| --- | --- | --- |
| `draft` | aucun outil réel ; simulateurs | evals hors ligne au-dessus du seuil fixé par l'owner |
| `shadow` | lecture ; ses propositions d'écriture sont journalisées, pas exécutées | écart mesuré entre ses propositions et les décisions humaines |
| `read_only` | outils en lecture seule | période sans incident, coût par session dans le budget |
| `write_with_approval` | écritures, chacune approuvée hors du modèle | taux d'approval refusée faible et stable, evals de non-régression |
| `write_bounded` | écritures sous plafonds sans approval systématique | revue de sécurité, kill switch testé |
| `deprecated`, `retired` | droits retirés, audit conservé | — |

La rétrogradation suit le même chemin à l'envers, et doit être aussi simple qu'un changement de statut. Le passage de la lecture à l'écriture est la décision la plus lourde : c'est là que se jouent l'[approval hors du modèle](../protocoles/interfaces-agent-ready.md) et les [simulations déterministes](../fiabilite-evals/deterministic-simulation-testing.md).

### La policy-as-code sur les tool calls

Le PEP construit une entrée (qui, au nom de qui, quel tenant, quel outil, quels arguments) et interroge le PDP. La politique, ici écrite pour OPA (Rego), lit le registre et les limites des tenants comme des données. Ses règles :

| Règle | Effet | Pourquoi |
| --- | --- | --- |
| Refus par défaut | aucun tool call n'est permis sans qu'aucune règle de refus ne s'applique ; chaque refus porte une raison lisible | rien ne passe par oubli ; la raison est écrite dans l'audit |
| Outil inconnu du registre | refus | ce qui n'est pas au registre n'est pas appelable |
| Outil non autorisé pour cet agent | refus | chaque agent n'a que les outils de sa fiche |
| Stade insuffisant pour écrire | refus de tout outil qui n'est pas en lecture, sauf aux stades `write_with_approval` et `write_bounded` | les droits d'écriture se gagnent par promotion, pas par configuration |
| Ressource d'un autre tenant | refus si le tenant de la ressource diffère de celui du sujet | le modèle peut proposer un identifiant de réservation d'un autre client ; le tenant est vérifié sur la ressource, pas seulement sur le sujet |
| Plafond de montant du tenant dépassé | refus ; un montant ou un plafond absent est aussi refusé | échec fermé : une donnée manquante ne vaut pas autorisation |
| Approval requise | obligation renvoyée au PEP, en plus de la décision, au stade `write_with_approval` ou au-delà du seuil d'auto-approbation du tenant | la politique dit quoi exiger ; le PEP l'exécute (déclencher CIBA, attendre) |

Le registre et les limites vivent dans les données de la politique, pas dans son code : les owners changent un plafond sans réécrire la politique.

La politique est versionnée, testée, et sa version est écrite dans chaque événement d'audit. Le PDP tourne près du PEP (sidecar ou bibliothèque) pour garder la latence d'une décision faible. Cedar est une alternative à Rego, avec un langage plus contraint et analysable.

### L'audit

Chaque décision et chaque action produit un événement structuré. Il porte des identifiants et des empreintes, pas de contenu brut :

| Champ ou mesure | Rôle | Pourquoi |
| --- | --- | --- |
| `event_id`, `at` | identifie et date l'événement | ordonner, dédoublonner, chaîner les événements par hash |
| `tenant_id` | le tenant concerné | filtrer l'accès à l'audit par tenant, comme les traces |
| `subject`, `client_id`, `actor_chain` | qui, au nom de qui : issus du token (voir [Identité et délégation](./identite-agents-delegation.md)) | l'agent et l'utilisateur sont deux responsabilités différentes |
| `agent` : identifiant, version, version de prompt | quel agent, dans quelle configuration | relier un incident à une version d'agent ou de prompt |
| `tool` : nom, version du contrat | quel outil | interpréter les arguments selon le contrat en vigueur |
| `args_sha256`, `idempotency_key` | empreinte des arguments, clé de l'intention | prouver ce qui a été demandé sans stocker le contenu ; relier les rappels d'une même intention |
| `decision` : résultat, version de la politique, obligations, raisons du refus | selon quelle règle | rejouer une décision contestée |
| `approval` : identifiant, méthode, auteur, empreinte du payload approuvé | avec quelle approval | prouver que l'accord portait sur cette opération précise |
| `outcome` : statut, référence dans le system of record | ce qui s'est réellement passé | rapprocher l'audit du system of record (un PNR, par exemple) |
| `trace_id` | corrélation OpenTelemetry | relier l'audit aux traces techniques sans les fusionner |
| Immuabilité | stockage append-only, objet en WORM (par exemple S3 Object Lock), chaînage par hash | un audit modifiable par l'équipe auditée ne prouve rien |
| Rétention | durée par catégorie d'événement, décidée avec le juridique | ni « tout, pour toujours », ni « 30 jours par défaut » |

**Audit et RGPD.** Immuabilité et droit à l'effacement se contredisent si l'audit contient des données personnelles. Trois mesures les réconcilient : minimisation (identifiants pseudonymes, empreintes plutôt que contenus), séparation (la table de correspondance pseudonyme → personne vit hors de l'audit, effaçable), et *crypto-shredding* (les champs personnels sont chiffrés avec une clé par personne ; détruire la clé rend les données illisibles sans toucher au log). Les prompts et réponses complets, s'ils sont conservés pour le debug ou les evals, relèvent d'un autre stockage, d'une durée plus courte et d'un accès plus restreint.

### Multi-tenancy

Un tenant est une frontière de confiance. Pour un système agentique, elle traverse plus de couches qu'une application classique.

| Couche | Risque sans isolation | Mesure |
| --- | --- | --- |
| Données métier | un agent lit les réservations d'un autre client | `tenant_id` imposé par le serveur, jamais par le modèle ; row-level security, ou schéma ou base par tenant |
| Retrieval, index vectoriel | un passage d'un document d'un autre client remonte dans le contexte | filtre de tenant appliqué côté serveur ; index par tenant pour les clients sensibles |
| Prompts et règles | la politique voyage d'un client appliquée à un autre | prompts versionnés par tenant dans le [prompt registry](../fondamentaux/prompt-registry.md) ; les règles chiffrées dans la policy, pas dans le prompt |
| Mémoire et sessions | un résumé de session réutilisé pour un autre utilisateur | clés de session préfixées par tenant et utilisateur |
| Caches | une réponse mise en cache pour un client servie à un autre | clé de cache incluant le tenant **et** le contexte d'autorisation ; prudence particulière avec les caches sémantiques |
| Credentials vers les fournisseurs | réservation faite sur le contrat d'un autre client | credentials par tenant, résolus par la plateforme |
| Quotas et budget d'inférence | noisy neighbor : un client épuise les quotas du fournisseur de modèle | rate limiting et budget de tokens par tenant au model gateway ; files et priorités ; capacité dédiée pour les gros tenants |
| Logs et traces | un support voit les données de tous les clients | `tenant_id` sur chaque span, accès filtré par tenant |

Le noisy neighbor est plus sévère qu'en SaaS classique : le coût d'une requête agentique varie fortement selon le nombre de tool calls et la taille du contexte, et les quotas du fournisseur de modèle sont souvent partagés par toute la plateforme. Un budget par tenant, compté en tokens et en tool calls, et appliqué **avant** l'appel au modèle, est la protection de base.

### Les limites d'autonomie

| Limite | Portée | Effet au dépassement | Point de départ, à calibrer |
| --- | --- | --- | --- |
| Tool calls par mission | une session ou une task | arrêt de la boucle, réponse fixe, escalade | quelques dizaines |
| Tokens par mission | une session | idem | selon le coût cible par parcours |
| Durée par mission | une session | idem | quelques minutes en conversationnel |
| Montant par opération | un tool call d'écriture | refus ou approval obligatoire | plafond défini par le tenant |
| Montant cumulé | agent × tenant × jour | refus | plafond défini par le tenant |
| Taux d'erreur ou de refus | agent | circuit breaker : retour en `read_only` | seuil relatif à la ligne de base |

Ces limites sont dans le PEP et le harness (voir [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)), jamais seulement dans le prompt.

Le **kill switch** agit à plusieurs niveaux : un outil (pour tous les agents), un agent (pour tous les tenants), un tenant (pour tous les agents), ou la flotte entière. Il est lu par le PEP à chaque tool call, sans redéploiement, et son activation est elle-même auditée. Son comportement est défini à l'avance : les tool calls en cours d'approval sont annulés, les sagas en cours finissent leur compensation (voir [Booking saga](../cas-usage-voyage/booking-saga.md)), l'utilisateur reçoit un message fixe. Un kill switch jamais testé ne fonctionne pas le jour où il sert : il fait partie des exercices réguliers.

### Le cadre réglementaire

- **RGPD** : base légale, minimisation, durées de conservation, droits des personnes, contrats avec les fournisseurs de modèles en tant que sous-traitants, transferts hors UE. Il s'applique dès qu'un prompt contient une donnée personnelle, ce qui est le cas de presque tout parcours de voyage.
- **AI Act européen** (règlement (UE) 2024/1689) : une approche graduée selon le niveau de risque du système, avec des obligations qui entrent en application par étapes. Elle comporte notamment des obligations de transparence envers les personnes qui interagissent avec une IA, et des exigences renforcées (gestion des risques, journalisation, supervision humaine, documentation) pour les systèmes classés à haut risque. La qualification d'un système donné relève d'une analyse juridique ; le calendrier d'application est à suivre, il a fait l'objet de propositions d'ajustement.

Le control plane décrit ici ne garantit pas la conformité ; il produit les éléments qu'une démarche de conformité demande : inventaire, règles explicites, supervision humaine documentée, journalisation.

## Application : une agence de voyage, plusieurs clients entreprises

Une agence de voyage d'affaires (TMC) déploie l'assistant de voyage pour plusieurs entreprises clientes. Chaque entreprise est un tenant.

| Élément | Tenant `acme` | Tenant `globex` |
| --- | --- | --- |
| Politique voyage | économie sous 4 h de vol, plafond hôtel par ville | premium autorisé pour les directeurs |
| Approval | manager au-delà de 800 EUR | toute réservation hors politique |
| Agents activés | assistant voyage (`write_with_approval`), agent servicing (`read_only`) | assistant voyage (`write_bounded`) |
| Credentials fournisseurs | contrat négocié `acme` | contrat négocié `globex` |
| Budget d'inférence | quota mensuel de tokens et de tool calls | quota mensuel distinct |
| Rétention de l'audit | selon le contrat `acme` | selon le contrat `globex` |

Décisions :

- **La politique voyage de chaque entreprise est de la donnée pour le policy engine**, pas un paragraphe du system prompt. Le modèle peut la connaître pour bien proposer ; il ne peut pas la contourner pour agir.
- **Hors politique ne veut pas dire refus** : la politique renvoie l'obligation `approval`, et le PEP envoie la demande au manager désigné par le tenant (CIBA ou notification), avec le motif. L'événement d'audit porte l'approbateur, pas seulement le voyageur.
- **L'agent servicing de `acme` reste en `read_only`** tant que ses evals sur les échanges et remboursements ne passent pas ; sa promotion est une ligne du registre, revue par l'owner et par l'agence.
- **Le tenant est dérivé du token** (claim du voyageur), jamais d'un argument proposé par le modèle. Un `bookingId` d'un autre tenant est refusé par la règle « ressource d'un autre tenant ».
- **Le budget d'inférence est compté par tenant** au model gateway. Une campagne de réservations de `globex` ne ralentit pas `acme` ; au-delà du quota, l'assistant de `globex` passe en mode dégradé (recherche seulement) plutôt que de consommer la capacité commune.
- **Le kill switch par tenant** permet de suspendre l'assistant pour un client (contrat, incident, demande) sans toucher aux autres.

## Compromis et alternatives

| Option | Gain | Coût | Quand la choisir |
| --- | --- | --- | --- |
| Règles dans le prompt | aucune infrastructure | non garanties, non auditables, contournables | jamais seules pour une règle qui engage |
| Règles codées dans chaque outil | simple, proche du métier | dispersées, incohérentes entre outils, pas de vue d'ensemble | une poignée d'outils, une seule équipe |
| PEP central + policy-as-code | règles uniques, testées, versionnées, auditables | un composant critique de plus, sur le chemin de chaque tool call | dès plusieurs agents, outils ou tenants |
| Isolation logique (`tenant_id`, RLS) | coût faible, mutualisation | une erreur de filtre expose tout | défaut pour la plupart des tenants |
| Isolation physique (base, index, déploiement par tenant) | rayon d'impact limité au tenant | coût et exploitation multipliés | tenants sensibles ou contractuellement exigeants |
| Modèle en *pool* partagé | coût mutualisé | noisy neighbor | défaut, avec quotas par tenant |
| Capacité de modèle dédiée | latence et débit garantis | coût fixe | gros tenants, SLO contractuels |

## Pièges

- **Un registre déclaratif que rien n'applique.** Si le PEP ne refuse pas un outil absent du registre, le registre n'est qu'un wiki.
- **Le tenant passé en argument du tool call.** Le modèle peut l'inventer ou se le faire souffler ; le tenant vient du token.
- **Un cache partagé entre tenants.** Le cas le plus discret de fuite : la clé de cache doit contenir le tenant et le contexte d'autorisation.
- **L'audit dans les logs applicatifs.** Rotation, modification possible, données personnelles mêlées : l'audit est un flux séparé, avec sa propre rétention.
- **Le prompt complet dans l'audit.** Il contient des données personnelles et rend l'effacement impossible ; l'audit garde des identifiants et des empreintes.
- **Un PEP qui laisse passer quand le PDP ne répond pas.** Échec fermé pour les écritures ; pour les lectures, la décision est explicite et documentée.
- **Une promotion sans preuve.** Passer en écriture parce que « ça marche bien en démo », sans evals ni période d'observation.
- **Un kill switch qui exige un déploiement.** Il doit agir en secondes, depuis une console, avec un audit de son usage.

## Questions d'architecte

1. **Où vit la règle « pas de réservation au-delà de 1 000 EUR sans accord » ?** Dans la politique (données du tenant) appliquée par le PEP ; le prompt peut l'expliquer au modèle, il ne la fait pas respecter.
2. **Comment promouvoir un agent de la lecture à l'écriture ?** Par un changement de stade dans le registre, conditionné à des evals, une période en `shadow` ou `read_only`, et une approval hors du modèle sur chaque écriture au départ.
3. **Que doit contenir un événement d'audit pour une réservation ?** Le sujet, le client, la chaîne d'acteurs, l'outil et sa version, l'empreinte des arguments, la décision et la version de la politique, l'approval et sa preuve, le résultat.
4. **Comment concilier audit immuable et droit à l'effacement ?** Pseudonymisation et minimisation dans l'audit, table de correspondance effaçable à part, crypto-shredding des champs personnels.
5. **Comment éviter qu'un tenant dégrade les autres ?** Budget de tokens et de tool calls par tenant appliqué avant l'appel au modèle, files et priorités, capacité dédiée pour les tenants qui le justifient.

## Voir aussi

- [Sécurité et autorisation MCP](mcp-authorization.md).
- [Prompt injection et exfiltration](prompt-injection.md).
- [Identité des agents : OAuth2 et délégation](./identite-agents-delegation.md)
- [Guardrails et escalade](./guardrails-et-escalade.md)
- [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md)
- [Agent loop et harness](../fondamentaux/agent-loop-et-harness.md)
- [Intégrer un MCP server](../protocoles/integration-mcp-server.md)
- [Exigences non fonctionnelles (cas voyage)](../cas-usage-voyage/exigences.md)
- [Deterministic simulation testing](../fiabilite-evals/deterministic-simulation-testing.md)

## Sources

- Open Policy Agent, documentation : <https://www.openpolicyagent.org/docs/latest/>
- Cedar, langage de politiques : <https://www.cedarpolicy.com/>
- OWASP, *Top 10 for LLM Applications* : <https://genai.owasp.org/llm-top-10/>
- Microsoft Azure Architecture Center, *Architect multitenant solutions on Azure* : <https://learn.microsoft.com/en-us/azure/architecture/guide/multitenant/overview>
- Microsoft Azure Architecture Center, *Noisy Neighbor antipattern* : <https://learn.microsoft.com/en-us/azure/architecture/antipatterns/noisy-neighbor/noisy-neighbor>
- Règlement (UE) 2024/1689 (AI Act) : <https://eur-lex.europa.eu/eli/reg/2024/1689/oj>
- Règlement (UE) 2016/679 (RGPD) : <https://eur-lex.europa.eu/eli/reg/2016/679/oj>
- NIST, *AI Risk Management Framework* : <https://www.nist.gov/itl/ai-risk-management-framework>
