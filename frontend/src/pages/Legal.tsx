import { Link } from 'react-router-dom';

const contact = <a href="mailto:finance@urielgroup.fr">finance@urielgroup.fr</a>;

export default function Legal({ page }: { page: 'mentions' | 'privacy' | 'terms' }) {
  const title = page === 'mentions' ? 'Mentions légales' : page === 'privacy' ? 'Confidentialité' : 'Utilisation du questionnaire';
  return <main className="container" style={{ maxWidth: 850, paddingTop: 40, paddingBottom: 60 }}>
    <Link to="/">← IMMO DIASPO RENTIER</Link><h1>{title}</h1>
    {page === 'mentions' && <>
      <p>Éditeur : <strong>URIEL GROUP Afrique, SARL.</strong></p>
      <p>Abidjan, Cocody Riviera 3 Triangle, non loin de la clinique Saint Viateur, immeuble construit sur le lot 253, îlot 23, rez-de-chaussée, porte n° 3, BPM 721 Cidex 03.</p>
      <p>Contact : {contact}.</p><p>Hébergement technique : VPS Hostinger.</p>
    </>}
    {page === 'privacy' && <>
      <h2>Votre demande et vos informations</h2>
      <p>URIEL GROUP Afrique utilise les informations du questionnaire pour comprendre votre projet immobilier et vous recontacter à ce sujet. Le formulaire recueille votre situation personnelle et professionnelle, votre pays de résidence, les informations financières que vous renseignez, les caractéristiques de votre projet et vos coordonnées. L’origine d’une campagne peut aussi être enregistrée.</p>
      <p>Les réponses sont sauvegardées au fil des étapes pour permettre la reprise du questionnaire. Un identifiant technique et un jeton de reprise sont conservés dans votre navigateur. Les collaborateurs autorisés peuvent consulter les réponses ; les coordonnées d’un questionnaire non envoyé ne doivent pas servir à une prospection commerciale.</p>
      <p>La validation finale crée une demande et enregistre la date et la version du consentement. Les données sont hébergées sur le serveur Hostinger utilisé par URIEL GROUP Afrique. L’application ne transmet actuellement pas automatiquement ces demandes au CRM.</p>
      <h2>Conservation</h2>
      <p>Les réponses non envoyées sont supprimées après 30 jours d’inactivité. Les demandes envoyées sont supprimées après 3 ans. Les sauvegardes techniques sont conservées 30 jours ; une donnée supprimée de l’application peut donc y subsister jusqu’à l’expiration de la sauvegarde. Une vérification quotidienne applique ces délais.</p>
      <h2>Vos demandes concernant les données</h2>
      <p>Pour demander une correction, une suppression ou l’arrêt des prises de contact concernant votre demande, écrivez à {contact}.</p>
      <h2>Stockage dans votre navigateur</h2>
      <p>Le site utilise le stockage technique nécessaire à la reprise du questionnaire et les cookies nécessaires à la connexion de l’administration. Aucun outil publicitaire ou de mesure d’audience externe n’est ajouté dans ce déploiement.</p>
    </>}
    {page === 'terms' && <>
      <p>Le questionnaire permet de communiquer un projet à URIEL GROUP Afrique. Son envoi ne réalise ni achat, ni réservation, ni paiement. Toute suite commerciale sera convenue séparément avec l’équipe.</p>
      <p>Renseignez seulement des informations utiles à votre propre demande ; aucun mot de passe ni document d’identité n’est demandé dans ce formulaire.</p><p>Contact : {contact}.</p>
    </>}
    <p><Link to="/mentions-legales">Mentions légales</Link> · <Link to="/confidentialite">Confidentialité</Link> · <Link to="/conditions-utilisation">Utilisation du questionnaire</Link></p>
  </main>;
}
