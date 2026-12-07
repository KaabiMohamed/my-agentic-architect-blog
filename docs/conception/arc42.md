---
title: arc42
sidebar_label: arc42
sidebar_position: 1
description: "arc42, un gabarit de documentation d'architecture en douze questions, appliqué à l'assistant de pré-consultation : plan, traçabilité, ajouts propres à un système agentique."
---

# arc42

arc42 est un gabarit de documentation d'architecture : douze sections, chacune répondant à une question précise. Il ne prescrit ni méthode ni notation, il dit seulement ce qu'un dossier doit couvrir.

:::tip En bref
- arc42 est une liste de contrôle en douze questions, pas un formulaire à remplir intégralement.
- Une section vide avec « sans objet, parce que… » vaut mieux qu'une page creuse.
- Il se combine avec C4 (schémas), les ADR (décisions) et DDD (glossaire, découpage).
- Sa vraie valeur est la traçabilité : une exigence se suit jusqu'à une décision, un risque et une preuve.
- Pour un système agentique, il faut l'enrichir : invariants et leur garant, modes d'échec de chaque appel au modèle, statut des affirmations.
:::

## Le concept

arc42 a été proposé par Gernot Starke et Peter Hruschka. Le gabarit est libre d'usage et volontairement neutre : il ne dit ni comment dessiner, ni comment décider, ni quel outil utiliser. Il fixe un plan.

| # | Section arc42 | Question |
| --- | --- | --- |
| 1 | Introduction et objectifs | Pourquoi ce système, pour qui, avec quels objectifs de qualité ? |
| 2 | Contraintes | Qu'est-ce qui est imposé (réglementaire, technique, organisationnel) ? |
| 3 | Contexte et périmètre | Avec qui le système échange-t-il ? |
| 4 | Stratégie de solution | Quelles sont les quelques idées fondatrices ? |
| 5 | Vue en briques (*building blocks*) | De quoi le système est-il fait, par niveaux de zoom ? |
| 6 | Vue d'exécution (*runtime*) | Comment les briques collaborent sur les scénarios importants ? |
| 7 | Vue de déploiement | Sur quelle infrastructure tourne chaque brique ? |
| 8 | Concepts transverses | Quelles règles valent partout (sécurité, données, erreurs) ? |
| 9 | Décisions d'architecture | Qu'a-t-on décidé, et pourquoi ? |
| 10 | Exigences de qualité | Comment mesure-t-on « bien » ? |
| 11 | Risques et dette technique | Qu'est-ce qui peut mal tourner ? |
| 12 | Glossaire | Que veulent dire les mots ? |

arc42 délègue volontiers à d'autres outils : [C4](./c4.md) pour les schémas des sections 3 et 5, les [ADR](./adr.md) pour la section 9, le [DDD stratégique](./ddd-strategique.md) pour le glossaire et le découpage en contextes. 
## Le problème qu'il résout

Sans plan type, un dossier d'architecture souffre de trois maux.

- **Les oublis.** On décrit longuement les composants et on oublie les contraintes réglementaires, l'exploitation ou les risques. Le comité d'architecture les découvre en réunion.
- **Le mélange des niveaux.** Le pourquoi (objectifs), le quoi (briques) et le comment (scénarios) se retrouvent dans le même paragraphe.
- **L'absence de traçabilité.** Une exigence non fonctionnelle (« aucun événement de domaine perdu ») n'est reliée ni à une décision, ni à une mesure, ni à un risque. On ne sait pas si elle est tenue, ni par quoi.

arc42 répond par une liste de contrôle : chaque section est une question à laquelle le dossier répond, ou dit explicitement pourquoi il n'y répond pas. Le silence devient un choix visible.

## Application à l'assistant de pré-consultation

L'[assistant de pré-consultation](../cas-usage-pre-consultation/index.md) recueille, avant un rendez-vous de médecine générale, ce que le médecin veut savoir, puis produit une synthèse que le médecin relit. Produit fictif, conçu pour illustrer des patterns d'architecture. Ce n'est ni un dispositif médical ni un avis médical.

### Un plan inspiré d'arc42, pas recopié

Un dossier destiné à un comité gagne à commencer par une synthèse : le problème, la solution, trois décisions clés, trois risques, ce qui est demandé au comité. arc42 n'a pas de section « synthèse » ; on la place en tête et on garde une table de correspondance.

| Section du dossier | Contenu pour l'assistant | Section arc42 |
| --- | --- | --- |
| Synthèse | parcours en cinq étapes, le code possède le parcours, triage à chaque tour | 4, en résumé exécutif |
| Contexte et enjeux | gagner du temps de consultation ; RGPD, données de santé, hébergement certifié, pas de dispositif médical | 1 et 2 |
| Exigences | cas d'usage, [exigences non fonctionnelles](../cas-usage-pre-consultation/exigences.md) | 1 et 10 |
| Domaine | contextes Parcours, Triage, Synthèse ; glossaire ; invariants | 12, plus un ajout DDD |
| Vue contexte | patient, médecin, cabinet, Agenda et Identité patient existants, fournisseur de modèle | 3 |
| Vue containers | front, API, runtime d'agents, relais d'outbox, PostgreSQL, model gateway | 5 (niveau 1) |
| Architecture agentique | graphe d'un tour, état, ports, prompts, structured outputs | 5 (niveaux 2 et 3) et 8 |
| Vues dynamiques | tour nominal, tour avec red flag, fin de parcours et réactions | 6 |
| Données | stockage, chiffrement, rétention, purge après expiration | 8 |
| Sécurité | contenu patient non fiable, guardrails, échec fermé | 8 |
| Qualité et evals | evals par personas simulés, seuils bloquants en CI | 10 |
| Exploitation | déploiement, versions de prompts, alertes, coûts | 7 |
| Décisions | registre `ADR-PC-01`, `ADR-PC-02`… | 9 |
| Risques | probabilité, impact, mitigation | 11 |

La vue détaillée de ces sections est dans l'[architecture du cas d'usage](../cas-usage-pre-consultation/architecture.md). Ici, on regarde ce que la structure arc42 apporte.

### Trois ajouts propres à un système agentique

arc42 laisse libre le contenu de chaque section. Pour un assistant qui appelle un modèle de langage, trois ajouts se justifient.

**Les invariants et leur garant.** Le domaine liste ses règles toujours vraies, et chaque ligne dit *qui* la garantit. C'est le pont entre le domaine et l'architecture :

| Invariant | Garant |
| --- | --- |
| Une étape n'est validée que si ses slots obligatoires ont une preuve valide | l'agrégat `PreConsultation`, via `validate_slots` |
| Aucune progression tant que la pré-consultation est `suspendue_red_flag` | l'agrégat, qui refuse la commande, et le graphe, qui route vers `escalate` |
| Une pré-consultation terminée est immuable | l'agrégat |
| Un changement d'état et son événement sont enregistrés ensemble, ou pas du tout | l'[outbox](./outbox-idempotence.md), dans la même transaction |
| Le message d'urgence n'est jamais généré | une constante dans le code, affichée par le nœud `escalate` |

Un invariant sans garant est un vœu. La colonne « garant » oblige à dire si la règle tient par la structure (l'agrégat refuse), par le routage (le graphe ne passe jamais par là) ou par un modèle (le prompt le demande). La troisième réponse doit déclencher une alerte : un prompt ne garantit rien, il oriente. Voir [Le LLM propose, le code décide](../fondamentaux/llm-propose-code-decide.md).

**Une fiche par graphe.** La vue en briques au niveau 3 est libre. Le dossier impose un gabarit par graphe : rôle, déclencheur, état, nœuds avec leur modèle, timeout et retry, routage, modes d'échec, métriques. La ligne « mode d'échec » est obligatoire pour chaque nœud qui appelle un modèle. Pour le graphe d'un tour :

| Nœud | Appel au modèle | Mode d'échec |
| --- | --- | --- |
| `input_guard` | petit classifier, temperature 0 | échec fermé : on n'avance pas, on oriente vers un humain |
| `extract_slots` | structured output, JSON Schema strict | aucun slot proposé ; l'étape ne progresse pas, on relance |
| `write_reply` | rédaction de la réponse | réponse de repli fixe |
| `reply_guard` | classifier | échec fermé : la réponse est remplacée par la réponse de repli |

**Le statut de chaque affirmation.** Un dossier affirme beaucoup de choses. Chacune est classée : *vérifiée* (un test automatisé la prouve), *observée* (vue sur un modèle local de 7B, indicative) ou *à mesurer* (demande les modèles et les volumes cibles). C'est la réponse à la question « comment sait-on que c'est vrai ? », qu'arc42 ne pose pas explicitement.

### La chaîne de traçabilité

La structure permet de suivre un fil de bout en bout. Exemple avec l'escalade d'un red flag :

| Étape | Où dans le dossier |
| --- | --- |
| Exigence | « tout red flag détecté interrompt le parcours avant toute réponse générée » (exigences) |
| Invariant | aucune progression tant que `suspendue_red_flag` (domaine) |
| Décision | triage en couche à chaque tour, échec fermé (décisions) |
| Conception | graphe du tour : `input_guard` → `escalate` (architecture agentique) |
| Scénario | « tour avec red flag » (vues dynamiques) |
| Risque | faux négatif du input guard sur une formulation inhabituelle (risques) |
| Preuve | test d'acceptance du red flag (*vérifiée*) ; persona « red flag scripté » dans les evals (*observée*) |

Si l'un des maillons manque, la chaîne le montre. Un risque sans mitigation, une exigence sans preuve ou une décision qui ne protège aucun invariant sont des trous visibles.

## Compromis et alternatives

| Choix | Ce qu'il apporte | Ce qu'il coûte |
| --- | --- | --- |
| Plan inspiré d'arc42, renuméroté | ordre de lecture adapté au comité : synthèse, enjeux, puis technique | une table de correspondance à tenir |
| Section dédiée à l'architecture agentique | les graphes sont le cœur du sujet | elle mélange vue en briques et concepts transverses |
| Exploitation en tableau court | suffisant pour une cible non déployée | pas de vraie vue de déploiement (zones, réseaux) |
| Un fichier Markdown unique, versionné avec le code | diff Git, revue de code, slides générées | navigation par ancres dans un long document |

Alternatives possibles :

- **Gabarit d'entreprise** (« dossier d'architecture technique ») : familier au comité, souvent centré sur l'infrastructure et pauvre sur les décisions.
- **C4 seul** : excellent pour les schémas, muet sur les exigences, les risques et les décisions.
- **Wiki** : facile à éditer, mais sans version liée au code ni revue.
- **ISO/IEC/IEEE 42010** : norme de description d'architecture (points de vue, parties prenantes). Plus rigoureuse, plus lourde ; arc42 en est une mise en pratique légère.

## Pièges

- **Remplir pour remplir.** arc42 n'exige pas les douze sections. Une section vide qui explique pourquoi elle l'est informe plus qu'une page de généralités.
- **Le dossier qui dérive du code.** Le dossier décrit une cible ; le code n'en réalise souvent qu'une tranche. Il faut dire lequel fait foi quand ils divergent, et marquer les écarts connus.
- **Des valeurs non validées présentées comme acquises.** Un seuil de latence ou un taux de détection proposé doit porter la mention *(à valider)*. Elle distingue une hypothèse d'une exigence.
- **Les parties prenantes oubliées.** arc42 demande en section 1 une table des parties prenantes et de leurs attentes. Pour l'assistant : patients, médecins, secrétariat, délégué à la protection des données, exploitation. Les citer en passant ne suffit pas.
- **La vue de déploiement absente.** Pour des données de santé, la question « où tourne quoi, dans quelle zone, chez quel hébergeur » arrive vite. Mieux vaut l'ouvrir tôt, même en une page.
- **Des schémas qui ne sont plus à jour.** Un tableau modifié sans réexporter le schéma crée une incohérence silencieuse. La [fiche C4](./c4.md) en donne un exemple.

## Pour aller plus loin

- Gernot Starke, Peter Hruschka, site arc42.org : gabarit, exemples, documentation de chaque section.
- Gernot Starke, Michael Simons, Stefan Zörner, Ralf D. Müller, *arc42 by Example* (Leanpub).
- Norme ISO/IEC/IEEE 42010, *Architecture description*.
- Simon Brown, c4model.com, pour les schémas des sections 3 et 5.

## Voir aussi

- [arc42 en profondeur](../articles-de-fond/arc42.md) : article de fond, notation, outils et exemple voyage.
- [Modèle C4](./c4.md)
- [ADR](./adr.md)
- [DDD stratégique](./ddd-strategique.md)
- [Cas d'usage : exigences](../cas-usage-pre-consultation/exigences.md)
- [Cas d'usage : architecture](../cas-usage-pre-consultation/architecture.md)
- [Evals avec personas simulés](../fiabilite-evals/evals-personas-simules.md)
