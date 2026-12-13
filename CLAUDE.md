# Règles du projet

## Schémas

- **Tout schéma technique respecte le modèle C4** : contexte, paysage, containers, composants, dynamique ou déploiement. Le skill `schemas-c4` (`.claude/skills/schemas-c4/SKILL.md`) décrit la méthode. Il s'applique à chaque création ou modification d'un schéma dans `outils/schemas/`.
- Les schémas C4 se construisent avec `outils/schemas/c4.py` et doivent passer `python3 outils/schemas/verifier_c4.py <module>`.
- Seuls trois cas échappent à C4, et ils doivent être déclarés : les états d'un seul élément (`TYPE_SCHEMA = "etats"`), les étapes d'un traitement dans un seul élément (`TYPE_SCHEMA = "processus"`) et les schémas non techniques (`TYPE_SCHEMA = "conceptuel"`).
