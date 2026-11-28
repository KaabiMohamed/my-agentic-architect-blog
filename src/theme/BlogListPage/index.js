/**
 * Page de liste du blog (copie du thème classique de Docusaurus, licence MIT),
 * avec un en-tête de présentation sur la première page.
 */
import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import {PageMetadata, HtmlClassNameProvider, ThemeClassNames} from '@docusaurus/theme-common';
import BlogLayout from '@theme/BlogLayout';
import BlogListPaginator from '@theme/BlogListPaginator';
import SearchMetadata from '@theme/SearchMetadata';
import BlogPostItems from '@theme/BlogPostItems';
import BlogListPageStructuredData from '@theme/BlogListPage/StructuredData';
import styles from './styles.module.css';

function BlogListPageMetadata({metadata}) {
  const {
    siteConfig: {title: siteTitle},
  } = useDocusaurusContext();
  const {blogDescription, blogTitle, permalink} = metadata;
  const title = permalink === '/' ? siteTitle : blogTitle;
  return (
    <>
      <PageMetadata title={title} description={blogDescription} />
      <SearchMetadata tag="blog_posts_list" />
    </>
  );
}

function Presentation() {
  return (
    <header className={styles.hero}>
      <p className={styles.kicker}>Architecture IA agentique d'entreprise</p>
      <h1 className={styles.title}>My Agentic Architect Blog</h1>
      <p className={styles.lead}>
        Ce que j'apprends en devenant architecte de systèmes agentiques : boucles d'agent, MCP et A2A,
        sécurité, évaluation, mise en production. Chaque idée est confrontée à un même fil rouge :
        un assistant de voyage IA de niveau entreprise.
      </p>
      <div className={styles.links}>
        <Link className="button button--primary" to="/parcours/cas-usage-voyage">
          Le cas d'usage voyage
        </Link>
        <Link className="button button--secondary" to="/parcours/carte-des-sujets">
          La carte des sujets
        </Link>
      </div>
    </header>
  );
}

function BlogListPageContent({metadata, items, sidebar}) {
  return (
    <BlogLayout sidebar={sidebar}>
      {metadata.page === 1 && <Presentation />}
      <BlogPostItems items={items} />
      <BlogListPaginator metadata={metadata} />
    </BlogLayout>
  );
}

export default function BlogListPage(props) {
  return (
    <HtmlClassNameProvider className={clsx(ThemeClassNames.wrapper.blogPages, ThemeClassNames.page.blogListPage)}>
      <BlogListPageMetadata {...props} />
      <BlogListPageStructuredData {...props} />
      <BlogListPageContent {...props} />
    </HtmlClassNameProvider>
  );
}
