import { Link } from "react-router-dom";
import { openCookieSettings } from "../components/CookieConsent";
import "../styles/legal.css";

const contact = <a href="mailto:contact@urielgroup.fr">contact@urielgroup.fr</a>;

type LegalPage = "mentions" | "privacy" | "cookies" | "terms";

export default function Legal({ page }: { page: LegalPage }) {
  const title = page === "mentions"
    ? "Mentions légales"
    : page === "privacy"
      ? "Politique de confidentialité"
      : page === "cookies"
        ? "Politique de cookies"
        : "Utilisation du questionnaire";

  return (
    <main className="legal-page">
      <article className="legal-page__content">
      <Link className="legal-page__home" to="/">← IMMO DIASPO RENTIER</Link>
      <p className="legal-page__eyebrow">URIEL GROUP · INFORMATIONS JURIDIQUES</p>
      <h1>{title}</h1>
      {page === "mentions" && <>
        <p>www.urielgroup.fr</p>
        <p>Dernière mise à jour : novembre 2026</p>
        <h2>1. Éditeur du site</h2>
        <p>Le présent site est édité par URIEL GROUP, société par actions simplifiée (SAS) de droit français, au capital social de 51 000 €.</p>
        <p>Siège social : 8 Rue de Paris, 93130 Noisy-le-Sec, France<br />Immatriculation : RCS Bobigny — 850 018 037<br />Directeur de la publication : Bop Sandrino<br />Email : {contact}</p>
        <h2>2. Hébergement</h2>
        <p>Le site est hébergé par Hostinger International Ltd., 61 Lordou Vironos Street, 6023 Larnaca, Chypre. Site internet : <a href="https://www.hostinger.com">www.hostinger.com</a>.</p>
        <h2>3. Objet du site</h2>
        <p>Le site www.urielgroup.fr présente les activités, programmes et services développés ou accompagnés par Uriel Group, notamment le programme EMERGENCE 180, destiné à faciliter l'accès de la diaspora africaine et afro-caribéenne aux opportunités d'investissement immobilier en Afrique. Uriel Group intervient dans l'information, l'accompagnement des investisseurs et la mise en relation avec des partenaires immobiliers, financiers et professionnels.</p>
        <p>Uriel Group n'agit pas, dans le cadre des services présentés sur ce site, en qualité d'établissement bancaire et ne garantit pas l'obtention d'un financement. Les solutions de financement éventuellement présentées sont proposées par des établissements partenaires, sous réserve de leurs propres conditions d'éligibilité et d'acceptation. Les informations publiées sur le site sont fournies à titre informatif et ne constituent pas, à elles seules, une offre contractuelle de financement ou de vente immobilière.</p>
        <h2>4. Propriété intellectuelle</h2>
        <p>Les textes, images, photographies, vidéos, logos, éléments graphiques et autres contenus du site sont protégés par les dispositions applicables à la propriété intellectuelle. Toute reproduction, représentation, modification ou exploitation non autorisée est interdite, sauf autorisation préalable des titulaires des droits concernés ou exception prévue par la loi.</p>
        <h2>5. Responsabilité</h2>
        <p>Uriel Group s'efforce de fournir des informations exactes et régulièrement actualisées. Toutefois, les caractéristiques, prix, disponibilités, calendriers et conditions des programmes présentés peuvent évoluer. Les informations publiées sur le site ne remplacent pas les documents contractuels ni les vérifications nécessaires avant toute décision d'investissement. La responsabilité d'Uriel Group ne saurait être engagée du seul fait d'une décision prise sur la base des informations générales publiées sur le site, sous réserve des dispositions légales applicables.</p>
        <h2>6. Données personnelles et cookies</h2>
        <p>Uriel Group accorde une attention particulière à la protection des données personnelles des utilisateurs. Les modalités de collecte, d'utilisation et de protection de ces données sont détaillées dans notre <Link to="/confidentialite">Politique de confidentialité</Link>. Les informations relatives à l'utilisation des cookies et autres traceurs sont disponibles dans notre <Link to="/cookies">Politique de cookies</Link>.</p>
        <h2>7. Contact</h2>
        <p>Pour toute question relative au site ou à son contenu : URIEL GROUP, 8 Rue de Paris, 93130 Noisy-le-Sec, France. Email : {contact}</p>
      </>}

      {page === "privacy" && <>
        <p>www.urielgroup.fr</p>
        <p>Dernière mise à jour : novembre 2026</p>
        <h2>1. Responsable du traitement</h2>
        <p>Le site www.urielgroup.fr est édité par URIEL GROUP, société par actions simplifiée (SAS) de droit français, au capital social de 51 000 €, dont le siège social est situé au 8 Rue de Paris, 93130 Noisy-le-Sec, France, immatriculée au RCS de Bobigny sous le numéro 850 018 037. Contact : {contact}</p>
        <p>Uriel Group est responsable des traitements de données personnelles qu'elle détermine dans le cadre des formulaires de contact et de demande d'informations du site.</p>
        <h2>2. Données personnelles collectées</h2>
        <p>Selon la nature de la demande, les données suivantes peuvent être collectées :</p>
        <ul>
          <li>Nom et prénom ;</li>
          <li>Adresse email ;</li>
          <li>Numéro de téléphone ou WhatsApp ;</li>
          <li>Pays de résidence ;</li>
          <li>Situation professionnelle ;</li>
          <li>Budget ou capacité financière ;</li>
          <li>Type de projet immobilier ;</li>
          <li>Contenu du message transmis.</li>
        </ul>
        <p>Seules les informations nécessaires au traitement de la demande concernée sont sollicitées.</p>
        <h2>3. Finalités et bases légales</h2>
        <p>Les données sont utilisées pour répondre aux demandes de contact et d'informations, étudier les besoins exprimés, orienter les utilisateurs vers les services ou programmes correspondant à leur demande et assurer le suivi des échanges.</p>
        <p>Ces traitements reposent, selon la nature de la demande, sur l'intérêt légitime d'Uriel Group à répondre aux sollicitations reçues ou sur la réalisation de démarches précontractuelles demandées par l'utilisateur. Les données ne sont pas utilisées pour des campagnes de prospection commerciale indépendantes de la demande initiale sans base légale appropriée.</p>
        <h2>4. Destinataires des données</h2>
        <p>Les données sont accessibles aux personnes habilitées d'Uriel Group et, dans la mesure nécessaire, à ses prestataires techniques. Elles peuvent être communiquées à des partenaires immobiliers ou financiers lorsque cette transmission est nécessaire à la demande de l'utilisateur et après recueil de son accord spécifique. Aucune transmission de données personnelles à des partenaires situés en Côte d'Ivoire n'est actuellement prévue.</p>
        <h2>5. Conservation des données</h2>
        <p>Les données relatives aux demandes d'informations ne donnant pas lieu à une relation contractuelle sont conservées pendant une durée maximale de 12 mois après le dernier échange utile, puis supprimées ou anonymisées, sauf obligation légale ou nécessité justifiée de conservation. Les données associées à une relation contractuelle éventuelle font l'objet de durées de conservation adaptées aux obligations applicables.</p>
        <h2>6. Stockage et sécurité</h2>
        <p>Les données sont enregistrées dans un CRM ou une base de données externe et peuvent être traitées au moyen d'outils professionnels de messagerie, de suivi et de prise de rendez-vous. Uriel Group met en œuvre des mesures techniques et organisationnelles appropriées afin de limiter les accès non autorisés, la perte ou la divulgation des données.</p>
        <h2>7. Transferts internationaux</h2>
        <p>Certains prestataires techniques peuvent traiter des données en dehors de l'Espace économique européen. Lorsque de tels transferts ont lieu, Uriel Group veille à ce qu'ils reposent sur un mécanisme reconnu par le RGPD et sur les garanties applicables.</p>
        <h2>8. Droits des utilisateurs</h2>
        <p>Conformément à la réglementation applicable, les utilisateurs disposent notamment des droits d'accès, de rectification, d'effacement, de limitation, d'opposition et, lorsque les conditions sont réunies, de portabilité de leurs données.</p>
        <p>Ils peuvent exercer leurs droits en écrivant à {contact}. Ils peuvent également introduire une réclamation auprès de la Commission nationale de l'informatique et des libertés (CNIL), sur <a href="https://www.cnil.fr">www.cnil.fr</a>.</p>
        <h2>9. Cookies et traceurs</h2>
        <p>Le site peut utiliser des outils de mesure d'audience et de suivi publicitaire, notamment Google Analytics, Meta Pixel ou des solutions équivalentes. Les cookies et traceurs non essentiels soumis à consentement ne sont activés qu'après obtention du consentement de l'utilisateur. Les modalités de gestion de ces technologies sont précisées dans la <Link to="/cookies">Politique de cookies</Link>.</p>
        <h2>10. Mise à jour</h2>
        <p>Uriel Group peut modifier la présente politique afin de tenir compte des évolutions de ses services, de ses traitements ou de la réglementation applicable. La date de dernière mise à jour est indiquée en tête du document.</p>
      </>}

      {page === "cookies" && <>
        <p>www.urielgroup.fr</p>
        <p>Dernière mise à jour : novembre 2026</p>
        <h2>1. Objet</h2>
        <p>Le site www.urielgroup.fr, édité par URIEL GROUP SAS, peut utiliser des cookies et autres traceurs afin d'assurer son fonctionnement, de mesurer son audience et d'évaluer l'efficacité de ses actions de communication.</p>
        <p>Un cookie est un petit fichier enregistré sur le terminal de l'utilisateur lors de la consultation d'un site internet.</p>
        <h2>2. Catégories de cookies</h2>
        <p>Le site peut utiliser les catégories suivantes :</p>
        <h3>Cookies strictement nécessaires</h3>
        <p>Ils permettent le fonctionnement technique, la sécurité du site et la mémorisation des préférences de confidentialité. Ils ne nécessitent pas de consentement lorsqu'ils répondent aux conditions d'exemption prévues par la réglementation.</p>
        <h3>Cookies de mesure d'audience</h3>
        <p>Des outils tels que Google Analytics peuvent être utilisés pour analyser la fréquentation du site et améliorer l'expérience des visiteurs. Ces traceurs sont soumis au consentement préalable lorsqu'ils ne remplissent pas les conditions d'exemption applicables.</p>
        <h3>Cookies publicitaires</h3>
        <p>Des outils tels que Meta Pixel ou Google Ads peuvent être utilisés pour mesurer les performances des campagnes publicitaires et, selon les fonctionnalités activées, proposer des communications publicitaires adaptées. Ces traceurs nécessitent le consentement préalable de l'utilisateur.</p>
        <h2>3. Gestion du consentement</h2>
        <p>Lors de sa première visite, l'utilisateur peut accepter, refuser ou personnaliser les cookies non essentiels au moyen du bandeau de gestion du consentement. Le refus des cookies non essentiels n'empêche pas l'accès aux fonctionnalités principales du site. L'utilisateur peut modifier ou retirer son consentement à tout moment depuis le lien « Gérer les cookies » accessible sur le site.</p>
        <h2>4. Durée de conservation</h2>
        <p>La durée de vie des cookies dépend de leur finalité et de leur fournisseur. Les choix de consentement sont conservés pendant une durée proportionnée, puis renouvelés lorsque cela est nécessaire. Les durées applicables aux différents traceurs peuvent être consultées dans l'outil de gestion des cookies du site.</p>
        <h2>5. Services tiers</h2>
        <p>Certains cookies peuvent être déposés par des prestataires tiers, notamment Google ou Meta, lorsque leurs services sont activés et que le consentement requis a été obtenu. Le traitement des données associé à ces services est décrit dans notre <Link to="/confidentialite">Politique de confidentialité</Link> et, le cas échéant, dans les politiques des fournisseurs concernés.</p>
        <h2>6. Contact</h2>
        <p>Pour toute question relative à l'utilisation des cookies : URIEL GROUP SAS, 8 Rue de Paris, 93130 Noisy-le-Sec, France. Email : {contact}</p>
      </>}

      {page === "terms" && <>
        <p>Le questionnaire permet de communiquer un projet à URIEL GROUP. Son envoi ne réalise ni achat, ni réservation, ni paiement. Toute suite commerciale sera convenue séparément avec l'équipe.</p>
        <p>Renseignez seulement des informations utiles à votre propre demande ; aucun mot de passe ni document d'identité n'est demandé dans ce formulaire.</p>
        <p>Contact : {contact}.</p>
      </>}

      <p>
        <Link to="/mentions-legales">Mentions légales</Link>
        {" · "}<Link to="/confidentialite">Politique de confidentialité</Link>
        {" · "}<Link to="/cookies">Politique de cookies</Link>
        {" · "}<Link to="/conditions-utilisation">Utilisation du questionnaire</Link>
      </p>
      <button className="cookie-settings-link" type="button" onClick={openCookieSettings}>Gérer les cookies</button>
      </article>
    </main>
  );
}
