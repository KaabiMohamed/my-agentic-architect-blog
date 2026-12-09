import React from 'react';
import Footer from '@theme-original/DocItem/Footer';
import {useDoc} from '@docusaurus/plugin-content-docs/client';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';

/**
 * Ajoute sous chaque fiche la mention de co-écriture avec l'IA.
 * Le modèle vient du champ `modele_ia` de la fiche, sinon de la valeur par défaut du site.
 */
export default function FooterWrapper(props) {
  const {frontMatter} = useDoc();
  const {siteConfig} = useDocusaurusContext();
  const modele = frontMatter.modele_ia || siteConfig.customFields.modeleIaParDefaut;
  return (
    <>
      <p className="coecriture-ia">
        Rédigé par Mohamed Kaabi, co-écrit avec l'IA · modèle : <strong>{modele}</strong>
      </p>
      <Footer {...props} />
    </>
  );
}
