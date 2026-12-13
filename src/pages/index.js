import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import styles from './index.module.css';

const SECTIONS = [
  {
    numero: '01',
    titre: 'Concepts',
    stereotype: 'concept',
    cartes: [
      {titre: 'Fondamentaux des agents', lien: '/docs/fondamentaux', texte: 'Agent loop et harness, agent ou workflow, context engineering et RAG, patterns multi-agent.'},
      {titre: "Patterns de conception d'agents", lien: '/docs/patterns-agents', texte: 'Le LLM propose, le code décide : structured outputs, slots avec preuves, extraction puis rédaction, state graphs.'},
      {titre: 'Fiches patterns', lien: '/docs/fiches-patterns', texte: 'Un pattern d’architecture en 5 minutes : problème, schéma, garanties, pièges. Outbox, listen to yourself, event sourcing.'},
      {titre: 'Conception et méthode', lien: '/docs/conception', texte: 'arc42, C4, TOGAF, ADR, DDD, architecture hexagonale, example mapping et tests d’acceptance.'},
      {titre: "Le métier d'architecte", lien: '/docs/metier-architecte', texte: 'Architecte d’entreprise, solution et logiciel : rôles, livrables, gouvernance et référentiels.'},
      {titre: 'Protocoles', lien: '/docs/protocoles', texte: 'Tool contracts agent-ready pour MCP, intégration d’un MCP server, A2A, commerce agentique avec UCP et ACP.'},
      {titre: 'Intégration et événements', lien: '/docs/integration', texte: 'Agents sur Kafka et les systèmes existants, outbox et idempotence, exécution durable avec Temporal.'},
      {titre: 'Sécurité et identité', lien: '/docs/securite-identite', texte: 'OAuth2 et token exchange, mTLS, autorisation MCP, prompt injection, guardrails, gouvernance et audit.'},
      {titre: 'Fiabilité et evals', lien: '/docs/fiabilite-evals', texte: 'Evals et LLM-as-judge, personas simulés, deterministic simulation testing, OpenTelemetry et observabilité.'},
    ],
  },
  {
    numero: '02',
    titre: "Cas d'usage",
    stereotype: 'use case',
    cartes: [
      {titre: 'Voyage', lien: '/docs/cas-usage-voyage', texte: 'Architecture C4, booking saga, délégation et NFR d’un assistant de voyage IA.'},
      {titre: 'E-commerce', lien: '/docs/cas-usage-ecommerce', texte: 'Recherche de produits, checkout saga, contenu non fiable et NFR.'},
      {titre: 'Pré-consultation', lien: '/docs/cas-usage-pre-consultation', texte: 'Parcours en étapes tenu par le code, slots avec preuves, red flags et escalade.'},
      {titre: 'Portfolio', lien: '/docs/portfolio', texte: 'Les livrables d’architecte du cas voyage : ADR, threat model et PoC Java d’un MCP server.'},
    ],
  },
  {
    numero: '03',
    titre: 'Suivre',
    stereotype: 'log',
    cartes: [
      {titre: 'Veille', lien: '/docs/veille/agents-pilote-production', texte: 'Comptes rendus de podcasts et de talks sur les systèmes en production.'},
      {titre: 'Parcours', lien: '/docs/parcours', texte: 'Objectif, méthode, carte des sujets et références.'},
      {titre: 'Nouveautés', lien: '/nouveautes', texte: 'Le journal des ajouts au site, avec flux RSS.'},
      {titre: 'Glossaire', lien: '/docs/glossaire', texte: 'Les termes du site, une définition courte et la fiche qui les détaille.'},
    ],
  },
];

/** Un petit schéma d'architecture, dessiné comme sur un plan. */
function Plan() {
  return (
    <svg className={styles.plan} viewBox="0 0 420 300" role="img" aria-label="Schéma : un client, un agent, un MCP server et les systèmes existants">
      <defs>
        <marker id="fleche" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
          <path d="M0,0 L10,5 L0,10 z" className={styles.planFleche} />
        </marker>
      </defs>
      <g className={styles.planTraits}>
        <path d="M110 70 H170" markerEnd="url(#fleche)" />
        <path d="M290 70 H345 V120" markerEnd="url(#fleche)" />
        <path d="M230 100 V160" markerEnd="url(#fleche)" />
        <path d="M290 190 H345 V215" markerEnd="url(#fleche)" strokeDasharray="5 4" />
      </g>
      <g className={styles.planBoites}>
        <rect x="20" y="45" width="90" height="50" rx="6" />
        <rect x="170" y="40" width="120" height="60" rx="6" className={styles.planAccent} />
        <rect x="170" y="160" width="120" height="60" rx="6" />
        <rect x="300" y="120" width="100" height="46" rx="6" />
        <rect x="300" y="215" width="100" height="56" rx="6" />
      </g>
      <g className={styles.planTextes}>
        <text x="65" y="74">client</text>
        <text x="230" y="66" className={styles.planTitre}>agent</text>
        <text x="230" y="84">harness + LLM</text>
        <text x="230" y="186" className={styles.planTitre}>MCP server</text>
        <text x="230" y="204">tool contracts</text>
        <text x="350" y="147">approval</text>
        <text x="350" y="239">systems</text>
        <text x="350" y="254">of record</text>
      </g>
      <g className={styles.planCotes}>
        <text x="140" y="62" className={styles.planCoteCentre}>request</text>
        <text x="222" y="134" className={styles.planCoteDroite}>tools/call</text>
        <text x="20" y="290">fig. 1 · agent → MCP server → existant</text>
      </g>
    </svg>
  );
}

export default function Accueil() {
  return (
    <Layout
      title="Architecture d'entreprise, intégration et systèmes agentiques"
      description="The Architecture Blog : fiches de référence et articles sur l'architecture d'entreprise, l'intégration et les systèmes agentiques, appliqués au voyage, à l'e-commerce et à la pré-consultation.">
      <main className={clsx('blueprint-grid', styles.page)}>
        <header className={styles.hero}>
          <div className={styles.heroTexte}>
            <p className={styles.kicker}>// architecture · intégration · systèmes agentiques</p>
            <h1 className={styles.title}>
              The Architecture <span className={styles.titleAccent}>Blog</span>
            </h1>
            <p className={styles.lead}>
              Des fiches de référence pour concevoir, sécuriser et exploiter des systèmes d'entreprise,
              agents IA compris. Chaque concept est défini, dessiné, justifié, puis appliqué à des cas concrets :
              voyage, e-commerce, pré-consultation.
            </p>
            <div className={styles.actions}>
              <Link className="button button--primary button--lg" to="/docs">
                Lire la documentation
              </Link>
              <Link className={clsx('button button--lg', styles.boutonSecondaire)} to="/docs/cas-usage-voyage">
                Voir les cas d'usage
              </Link>
            </div>
          </div>
          <div className={styles.heroPlan}>
            <Plan />
          </div>
        </header>

        {SECTIONS.map((section) => (
          <section key={section.numero} className={styles.section} aria-label={section.titre}>
            <h2 className={styles.sectionTitre}>
              <span className={styles.sectionNumero}>{section.numero}</span>
              {section.titre}
            </h2>
            <div className={styles.grille}>
              {section.cartes.map((c) => (
                <Link key={c.lien} to={c.lien} className={styles.carte}>
                  <span className={styles.stereotype}>«{section.stereotype}»</span>
                  <h3 className={styles.carteTitre}>{c.titre}</h3>
                  <p className={styles.carteTexte}>{c.texte}</p>
                  <span className={styles.carteLien}>ouvrir →</span>
                </Link>
              ))}
            </div>
          </section>
        ))}
      </main>
    </Layout>
  );
}
