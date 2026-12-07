import React from 'react';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import styles from './index.module.css';

const CATEGORIES = [
  {
    titre: 'Fondamentaux des agents',
    lien: '/docs/fondamentaux',
    texte: 'Agent loop et harness, sessions et subagents, agent ou workflow, IA généraliste ou agent dédié.',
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
    titre: "Cas d'usage : voyage",
    lien: '/docs/cas-usage-voyage',
    texte: 'Architecture C4, booking saga, délégation et NFR d’un assistant de voyage IA.',
  },
  {
    titre: "Cas d'usage : e-commerce",
    lien: '/docs/cas-usage-ecommerce',
    texte: 'Architecture C4, checkout saga, contenu non fiable et NFR d’un assistant e-commerce IA.',
  },
  {
    titre: "Cas d'usage : pré-consultation",
    lien: '/docs/cas-usage-pre-consultation',
    texte: 'Parcours en étapes tenu par le code, slots avec preuves, red flags et escalade d’un assistant de pré-consultation.',
  },
  {
    titre: 'Veille',
    lien: '/docs/veille/agents-pilote-production',
    texte: 'Comptes rendus de podcasts et de talks sur les agents en production.',
  },
];

export default function Accueil() {
  return (
    <Layout
      title="Architecture IA agentique d'entreprise"
      description="Fiches de référence sur l'architecture de systèmes agentiques d'entreprise, appliquées au voyage, à l'e-commerce et à la pré-consultation.">
      <main className={styles.page}>
        <header className={styles.hero}>
          <p className={styles.kicker}>Architecture IA agentique d'entreprise</p>
          <h1 className={styles.title}>Concevoir, sécuriser et exploiter des systèmes agentiques</h1>
          <p className={styles.lead}>
            Des fiches de référence, rangées par catégorie : chaque concept est défini, expliqué avec un schéma,
            puis appliqué à des cas concrets de niveau entreprise : un assistant de voyage, un assistant e-commerce et un assistant de pré-consultation.
          </p>
          <div className={styles.actions}>
            <Link className="button button--primary button--lg" to="/docs">
              Lire la documentation
            </Link>
            <Link className="button button--secondary button--lg" to="/docs/cas-usage-voyage">
              Voir les cas d'usage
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
