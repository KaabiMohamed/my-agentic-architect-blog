import React from 'react';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import styles from './index.module.css';

const CATEGORIES = [
  {
    titre: 'Fondamentaux des agents',
    lien: '/docs/fondamentaux',
    texte: 'Agent loop et harness, sessions et subagents, agent ou workflow.',
  },
  {
    titre: 'Protocoles',
    lien: '/docs/protocoles',
    texte: 'Tool contracts agent-ready pour MCP, et A2A pour déléguer une mission à un autre agent.',
  },
  {
    titre: 'Sécurité et identité',
    lien: '/docs/securite-identite',
    texte: 'mTLS, CA, rotation des certificats, identité des services et des agents.',
  },
  {
    titre: 'Fiabilité et evals',
    lien: '/docs/fiabilite-evals',
    texte: 'Deterministic simulation testing : rendre un agent rejouable et vérifiable.',
  },
  {
    titre: "Cas d'usage voyage",
    lien: '/docs/cas-usage-voyage',
    texte: 'Architecture C4, booking saga, délégation et NFR d’un assistant de voyage IA.',
  },
  {
    titre: 'Veille',
    lien: '/docs/veille',
    texte: 'Comptes rendus de podcasts et de talks sur les agents en production.',
  },
];

export default function Accueil() {
  return (
    <Layout
      title="Documentation d'architecture IA agentique"
      description="Fiches de référence sur l'architecture de systèmes agentiques d'entreprise, appliquées à un assistant de voyage IA.">
      <main className={styles.page}>
        <header className={styles.hero}>
          <p className={styles.kicker}>Architecture IA agentique d'entreprise</p>
          <h1 className={styles.title}>Concevoir, sécuriser et exploiter des systèmes agentiques</h1>
          <p className={styles.lead}>
            Des fiches de référence, rangées par catégorie : chaque concept est défini, expliqué avec un schéma,
            puis appliqué à un même cas concret, un assistant de voyage IA de niveau entreprise.
          </p>
          <div className={styles.actions}>
            <Link className="button button--primary button--lg" to="/docs">
              Lire la documentation
            </Link>
            <Link className="button button--secondary button--lg" to="/docs/cas-usage-voyage">
              Voir le cas d'usage
            </Link>
          </div>
        </header>

        <section className={styles.grille} aria-label="Catégories">
          {CATEGORIES.map((c) => (
            <Link key={c.lien} to={c.lien} className={styles.carte}>
              <h2 className={styles.carteTitre}>{c.titre}</h2>
              <p className={styles.carteTexte}>{c.texte}</p>
              <span className={styles.carteLien}>Ouvrir →</span>
            </Link>
          ))}
        </section>
      </main>
    </Layout>
  );
}
