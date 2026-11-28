// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'My Agentic Architect Blog',
  tagline: "Parcours architecte IA agentique d'entreprise",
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
      onBrokenMarkdownLinks: 'warn',
    },
  },

  themes: ['@docusaurus/theme-mermaid'],

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          routeBasePath: '/',
          sidebarPath: './sidebars.js',
          editUrl: 'https://github.com/KaabiMohamed/my-agentic-architect-blog/edit/main/',
          showLastUpdateTime: false,
        },
        blog: false,
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      navbar: {
        title: 'My Agentic Architect Blog',
        items: [
          {type: 'docSidebar', sidebarId: 'main', position: 'left', label: 'Documentation'},
          {to: '/cas-usage-voyage', label: "Cas d'usage voyage", position: 'left'},
          {
            href: 'https://github.com/KaabiMohamed/my-agentic-architect-blog',
            label: 'GitHub',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        copyright: `© ${new Date().getFullYear()} Mohamed Kaabi`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
        additionalLanguages: ['java', 'yaml', 'json'],
      },
      mermaid: {
        theme: {light: 'neutral', dark: 'dark'},
      },
    }),
};

export default config;
