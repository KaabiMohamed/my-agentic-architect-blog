// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';

const REPO = 'https://github.com/KaabiMohamed/my-agentic-architect-blog';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'The Architecture Blog',
  tagline: "Architecture d'entreprise, intégration et systèmes agentiques",
  favicon: 'img/favicon.svg',

  stylesheets: [
    {
      href: 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap',
      type: 'text/css',
    },
  ],
  url: 'https://kaabimohamed.github.io',
  baseUrl: '/my-agentic-architect-blog/',
  organizationName: 'KaabiMohamed',
  projectName: 'my-agentic-architect-blog',
  trailingSlash: false,

  onBrokenLinks: 'throw',

  i18n: {
    defaultLocale: 'fr',
    locales: ['fr'],
  },

  markdown: {
    // Les fichiers .md sont lus en CommonMark (pas en MDX) : pas de souci avec { } ou < >.
    format: 'detect',
    mermaid: true,
    hooks: {
      onBrokenMarkdownLinks: 'throw',
    },
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        blog: {
          // Journal des ajouts au site, avec flux RSS et Atom.
          path: 'nouveautes',
          routeBasePath: 'nouveautes',
          blogTitle: 'Nouveautés',
          blogDescription: 'Les fiches, schémas et livrables ajoutés au site.',
          blogSidebarTitle: 'Dernières nouveautés',
          blogSidebarCount: 'ALL',
          showReadingTime: false,
          onUntruncatedBlogPosts: 'ignore',
          onInlineAuthors: 'ignore',
          feedOptions: {
            type: ['rss', 'atom'],
            title: 'The Architecture Blog · Nouveautés',
            description: 'Les fiches, schémas et livrables ajoutés au site.',
            copyright: `© ${new Date().getFullYear()} Mohamed Kaabi`,
            language: 'fr',
          },
        },
        docs: {
          routeBasePath: 'docs',
          path: 'docs',
          sidebarPath: './sidebars.js',
          editUrl: `${REPO}/edit/main/`,
          breadcrumbs: true,
          showLastUpdateTime: true,
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themes: [
    '@docusaurus/theme-mermaid',
    [
      '@easyops-cn/docusaurus-search-local',
      {
        hashed: true,
        language: ['fr', 'en'],
        indexBlog: false,
        docsRouteBasePath: '/docs',
        highlightSearchTermsOnTargetPage: true,
      },
    ],
  ],

  plugins: [
    [
      '@docusaurus/plugin-client-redirects',
      {
        // Anciennes adresses du blog, pour ne pas casser les liens déjà partagés.
        redirects: [
          {from: '/anatomie-d-un-agent', to: '/docs/fondamentaux/agent-loop-et-harness'},
          {from: '/simulation-deterministe-agent', to: '/docs/fiabilite-evals/deterministic-simulation-testing'},
          {from: '/protocole-a2a', to: '/docs/protocoles/a2a'},
          {from: '/mtls', to: '/docs/securite-identite/mtls'},
          {from: '/agents-pilote-production', to: '/docs/veille/agents-pilote-production'},
          {from: '/parcours', to: '/docs/parcours'},
          {from: '/parcours/carte-des-sujets', to: '/docs/parcours/carte-des-sujets'},
          {from: '/parcours/cas-usage-voyage', to: '/docs/cas-usage-voyage'},
          {from: '/parcours/references', to: '/docs/parcours/references'},
          {from: '/a-propos', to: '/'},
          // Ancienne catégorie « Articles de fond », fusionnée dans Conception et méthode.
          {from: '/docs/articles-de-fond', to: '/docs/conception'},
          {from: '/docs/articles-de-fond/modele-c4', to: '/docs/conception/c4'},
          {from: '/docs/articles-de-fond/arc42', to: '/docs/conception/arc42'},
          {from: '/docs/articles-de-fond/togaf', to: '/docs/conception/togaf'},
        ],
      },
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      image: 'img/social-card.png',
      metadata: [{name: 'keywords', content: "architecture, agents IA, MCP, intégration, Kafka, ADR, C4, arc42"}],
      colorMode: {
        respectPrefersColorScheme: true,
      },
      docs: {
        sidebar: {
          hideable: true,
          autoCollapseCategories: true,
        },
      },
      tableOfContents: {
        minHeadingLevel: 2,
        maxHeadingLevel: 3,
      },
      navbar: {
        title: 'The Architecture Blog',
        logo: {alt: 'The Architecture Blog', src: 'img/logo.svg', width: 28, height: 28},
        items: [
          {type: 'docSidebar', sidebarId: 'concepts', position: 'left', label: 'Concepts'},
          {type: 'docSidebar', sidebarId: 'casUsage', position: 'left', label: "Cas d'usage"},
          {type: 'docSidebar', sidebarId: 'veille', position: 'left', label: 'Veille'},
          {type: 'docSidebar', sidebarId: 'portfolio', position: 'left', label: 'Portfolio'},
          {type: 'docSidebar', sidebarId: 'parcours', position: 'left', label: 'Parcours'},
          {to: '/nouveautes', label: 'Nouveautés', position: 'right'},
          {href: REPO, label: 'GitHub', position: 'right'},
        ],
      },
      footer: {
        style: 'light',
        links: [
          {
            title: 'Concepts',
            items: [
              {label: 'Fondamentaux des agents', to: '/docs/fondamentaux'},
              {label: "Patterns de conception d'agents", to: '/docs/patterns-agents'},
              {label: 'Fiches patterns', to: '/docs/fiches-patterns'},
              {label: 'Conception et méthode', to: '/docs/conception'},
              {label: "Le métier d'architecte", to: '/docs/metier-architecte'},
              {label: 'Protocoles', to: '/docs/protocoles'},
              {label: 'Intégration et événements', to: '/docs/integration'},
              {label: 'Sécurité et identité', to: '/docs/securite-identite'},
              {label: 'Fiabilité et evals', to: '/docs/fiabilite-evals'},
              {label: 'Glossaire', to: '/docs/glossaire'},
            ],
          },
          {
            title: "Cas d'usage",
            items: [
              {label: 'Voyage', to: '/docs/cas-usage-voyage'},
              {label: 'E-commerce', to: '/docs/cas-usage-ecommerce'},
              {label: 'Pré-consultation', to: '/docs/cas-usage-pre-consultation'},
              {label: 'Portfolio (ADR, threat model, PoC)', to: '/docs/portfolio'},
            ],
          },
          {
            title: 'Suivre',
            items: [
              {label: 'Veille', to: '/docs/veille/agents-pilote-production'},
              {label: 'Parcours', to: '/docs/parcours'},
              {label: 'Nouveautés', to: '/nouveautes'},
              {label: 'Flux RSS', href: 'https://kaabimohamed.github.io/my-agentic-architect-blog/nouveautes/rss.xml'},
            ],
          },
          {
            title: 'Mohamed Kaabi',
            items: [{label: 'GitHub', href: 'https://github.com/KaabiMohamed'}],
          },
        ],
        copyright: `© ${new Date().getFullYear()} Mohamed Kaabi · contenu co-écrit avec l'intelligence artificielle`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.vsDark,
        additionalLanguages: ['java', 'yaml', 'json', 'bash'],
      },
    }),
};

export default config;
