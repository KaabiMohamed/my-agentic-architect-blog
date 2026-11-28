// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';

const REPO = 'https://github.com/KaabiMohamed/my-agentic-architect-blog';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'My Agentic Architect Blog',
  tagline: "Documentation d'architecture IA agentique d'entreprise",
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
    hooks: {
      onBrokenMarkdownLinks: 'throw',
    },
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        blog: false,
        docs: {
          routeBasePath: 'docs',
          path: 'docs',
          sidebarPath: './sidebars.js',
          editUrl: `${REPO}/edit/main/`,
          breadcrumbs: true,
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themes: [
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
        ],
      },
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: {
        respectPrefersColorScheme: true,
      },
      docs: {
        sidebar: {
          hideable: true,
          autoCollapseCategories: false,
        },
      },
      tableOfContents: {
        minHeadingLevel: 2,
        maxHeadingLevel: 3,
      },
      navbar: {
        title: 'My Agentic Architect',
        items: [
          {type: 'docSidebar', sidebarId: 'docs', position: 'left', label: 'Documentation'},
          {to: '/docs/cas-usage-voyage', label: "Cas d'usage voyage", position: 'left'},
          {to: '/docs/parcours', label: 'Parcours', position: 'left'},
          {href: REPO, label: 'GitHub', position: 'right'},
        ],
      },
      footer: {
        style: 'light',
        links: [
          {
            title: 'Documentation',
            items: [
              {label: 'Fondamentaux des agents', to: '/docs/fondamentaux'},
              {label: 'Protocoles', to: '/docs/protocoles'},
              {label: 'Sécurité et identité', to: '/docs/securite-identite'},
              {label: 'Fiabilité et evals', to: '/docs/fiabilite-evals'},
            ],
          },
          {
            title: 'Appliquer',
            items: [
              {label: "Cas d'usage voyage", to: '/docs/cas-usage-voyage'},
              {label: 'Veille', to: '/docs/veille'},
              {label: 'Parcours', to: '/docs/parcours'},
            ],
          },
          {
            title: 'Mohamed Kaabi',
            items: [{label: 'GitHub', href: 'https://github.com/KaabiMohamed'}],
          },
        ],
        copyright: `© ${new Date().getFullYear()} Mohamed Kaabi`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.vsDark,
        additionalLanguages: ['java', 'yaml', 'json', 'bash'],
      },
    }),
};

export default config;
