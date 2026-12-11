import React from 'react';
import Footer from '@theme-original/DocItem/Footer';

/**
 * Ajoute sous chaque fiche la signature de l'auteur et la mention de co-écriture avec l'IA.
 */
export default function FooterWrapper(props) {
  return (
    <>
      <div className="coecriture-ia">
        <span className="coecriture-ia__auteur">Mohamed Kaabi</span>
        <small className="coecriture-ia__mention">co-écrit avec l'intelligence artificielle</small>
      </div>
      <Footer {...props} />
    </>
  );
}
