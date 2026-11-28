# Vocabulaire du blog

Le blog est écrit en français, mais les **termes de métier restent en anglais** quand c'est ainsi que les praticiens les disent. On ne traduit pas un terme technique pour le plaisir de traduire.

## Règle

- **Un nom de concept, de composant, de protocole ou de pattern** reste en anglais : *harness*, *tool call*, *token*, *handshake*, *root CA*, *service mesh*, *threat model*…
- **La prose reste en français** : verbes, liaisons, explications. On écrit « l'agent appelle un outil », mais « le *tool call* revient au harness ».
- **Pas d'italique systématique** sur les termes anglais courants (token, workflow, prompt). Italique seulement à la première occurrence d'un terme moins connu, éventuellement suivi d'une glose française entre parenthèses.
- **Les mots français d'usage courant en informatique restent en français** : sécurité, observabilité, fiabilité, autorisation, authentification, révocation, rotation, cache, contexte, session, outil, modèle, agent.

## Correspondances

| À ne plus écrire | À écrire |
|---|---|
| harnais | harness |
| appel d'outil (le nom) | tool call (*tool calling* pour la capacité) |
| jeton (OAuth, LLM) | token (access token, short-lived token) |
| garde-fous | guardrails |
| consignes (au modèle) | prompt, system prompt, instructions |
| résumé du contexte | compaction |
| sous-agent | subagent |
| fenêtre de contexte | context window |
| compétences (Claude Code) | skills |
| poignée de main TLS | handshake TLS |
| autorité de certification, AC | Certificate Authority (CA) |
| AC racine | root CA |
| AC émettrice | issuing CA |
| épingler un certificat | certificate pinning |
| maillage de services | service mesh |
| maillage d'agents | agent mesh |
| passerelle (API) | API gateway |
| identité d'exécution | workload identity |
| fournisseur d'identité | identity provider (IdP) |
| service de jetons | Security Token Service (STS) |
| échange de jeton | token exchange |
| moindre privilège | least privilege |
| frontière de confiance | trust boundary |
| modèle de menaces | threat model |
| graine | seed |
| rejoueur | replayer |
| banc de simulation | simulation harness |
| pannes grises | gray failures |
| vivacité / sûreté | liveness / safety |
| injection de pannes | fault injection |
| journal (d'exécution) | log, trace |
| tâches longues | long-running tasks |
| humain dans la boucle | human-in-the-loop |
| approbation | approval |
| clé d'idempotence | idempotency key |
| nouvelle tentative | retry |
| délai d'expiration | timeout |
| limitation de débit | rate limiting |
| plan de contrôle | control plane |
| registre d'outils | tool registry |
| passerelle de modèles | model gateway |
| systèmes de référence | systems of record |
| après-vente (voyage) | servicing |
| rechercher / tarifer / réserver (étapes du parcours) | search / pricing / booking |
| revalidation du prix | repricing (revalidation) |
| émission du billet | ticketing |
| conteneurs / composants (C4) | containers / components |
| preuve de concept | PoC |
| retour arrière | rollback |
| déploiement canari | canary deployment |
| coupe-circuit | kill switch |
