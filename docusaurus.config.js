// @ts-check
import {themes as prismThemes} from 'prism-react-renderer';

const REPO = 'https://github.com/KaabiMohamed/my-agentic-architect-blog';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'My Agentic Architect Blog',
  tagline: "Architecture IA agentique d'entreprise, du concept à la production",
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
        blog: {
          routeBasePath: '/',
          path: 'blog',
          blogTitle: 'Blog',
          blogDescription:
            "Ce que j'apprends en devenant architecte de systèmes agentiques, appliqué à un assistant de voyage IA.",
          blogSidebarCount: 0,
          postsPerPage: 10,
          showReadingTime: true,
          tags: 'tags.yml',
          onInlineTags: 'throw',
          onInlineAuthors: 'throw',
          onUntruncatedBlogPosts: 'throw',
          editUrl: `${REPO}/edit/main/`,
          feedOptions: {
            type: ['rss', 'atom'],
            title: 'My Agentic Architect Blog',
            description: "Architecture IA agentique d'entreprise, du concept à la production.",
            copyright: `© ${new Date().getFullYear()} Mohamed Kaabi`,
            language: 'fr',
          },
        },
        docs: {
          routeBasePath: 'parcours',
          path: 'docs',
          sidebarPath: './sidebars.js',
          editUrl: `${REPO}/edit/main/`,
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      colorMode: {
        respectPrefersColorScheme: true,
      },
      navbar: {
        title: 'My Agentic Architect Blog',
        hideOnScroll: true,
        items: [
          {to: '/', label: 'Blog', position: 'left', activeBaseRegex: '^/my-agentic-architect-blog/?$'},
          {type: 'docSidebar', sidebarId: 'parcours', position: 'left', label: 'Parcours'},
          {to: '/parcours/cas-usage-voyage', label: "Cas d'usage voyage", position: 'left'},
          {to: '/tags', label: 'Sujets', position: 'left'},
          {to: '/a-propos', label: 'À propos', position: 'right'},
          {href: REPO, label: 'GitHub', position: 'right'},
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Lire',
            items: [
              {label: 'Tous les billets', to: '/archive'},
              {label: 'Par sujet', to: '/tags'},
              {label: 'Flux RSS', href: 'pathname:///rss.xml'},
            ],
          },
          {
            title: 'Le parcours',
            items: [
              {label: 'Carte des sujets', to: '/parcours/carte-des-sujets'},
              {label: "Cas d'usage voyage", to: '/parcours/cas-usage-voyage'},
              {label: 'Références', to: '/parcours/references'},
            ],
          },
          {
            title: 'Ailleurs',
            items: [
              {label: 'À propos', to: '/a-propos'},
              {label: 'GitHub', href: REPO},
            ],
          },
        ],
        copyright: `© ${new Date().getFullYear()} Mohamed Kaabi · Schémas draw.io, modifiables depuis le dépôt.`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
        additionalLanguages: ['java', 'yaml', 'json', 'bash'],
      },
    }),
};

export default config;
