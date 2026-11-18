import { useEffect, useState } from "react";

const STORAGE_KEY = "uriel-cookie-consent-v1";
const SETTINGS_EVENT = "uriel:manage-cookies";
export const CONSENT_UPDATED_EVENT = "uriel:cookie-consent-updated";
const CONSENT_TTL_MS = 180 * 24 * 60 * 60 * 1000;

type Preferences = { analytics: boolean; advertising: boolean };
type SavedPreferences = Preferences & { version: 1; savedAt: number };

export function openCookieSettings() {
  window.dispatchEvent(new Event(SETTINGS_EVENT));
}

function parsePreferences(value: string): SavedPreferences | null {
  const parsed: unknown = JSON.parse(value);
  if (typeof parsed !== "object" || parsed === null) return null;
  if (!("version" in parsed) || !("savedAt" in parsed) || !("analytics" in parsed) || !("advertising" in parsed)) return null;
  if (
    parsed.version !== 1 ||
    typeof parsed.savedAt !== "number" ||
    typeof parsed.analytics !== "boolean" ||
    typeof parsed.advertising !== "boolean"
  ) return null;
  return {
    version: 1,
    savedAt: parsed.savedAt,
    analytics: parsed.analytics,
    advertising: parsed.advertising,
  };
}

export function readSavedPreferences(): SavedPreferences | null {
  const stored = window.localStorage.getItem(STORAGE_KEY);
  if (!stored) return null;
  const preferences = parsePreferences(stored);
  if (
    !preferences ||
    preferences.savedAt > Date.now() ||
    Date.now() - preferences.savedAt >= CONSENT_TTL_MS
  ) return null;
  return preferences;
}

export default function CookieConsent() {
  const [isOpen, setIsOpen] = useState<boolean | null>(null);
  const [customizing, setCustomizing] = useState(false);
  const [analytics, setAnalytics] = useState(false);
  const [advertising, setAdvertising] = useState(false);
  const [storageError, setStorageError] = useState("");

  useEffect(() => {
    const openSettings = () => {
      setCustomizing(false);
      setIsOpen(true);
    };
    window.addEventListener(SETTINGS_EVENT, openSettings);
    try {
      const preferences = readSavedPreferences();
      if (preferences) {
        setAnalytics(preferences.analytics);
        setAdvertising(preferences.advertising);
        setIsOpen(false);
      } else {
        setIsOpen(true);
      }
    } catch (error) {
      console.error("Impossible de lire les préférences de cookies.", error);
      setStorageError("Les préférences de cookies ne peuvent pas être lues. Veuillez faire un nouveau choix.");
      setIsOpen(true);
    }
    return () => window.removeEventListener(SETTINGS_EVENT, openSettings);
  }, []);

  const savePreferences = (preferences: Preferences) => {
    const saved: SavedPreferences = { version: 1, savedAt: Date.now(), ...preferences };
    try {
      window.localStorage.setItem(STORAGE_KEY, JSON.stringify(saved));
      setAnalytics(preferences.analytics);
      setAdvertising(preferences.advertising);
      setStorageError("");
      setIsOpen(false);
      window.dispatchEvent(new Event(CONSENT_UPDATED_EVENT));
    } catch (error) {
      console.error("Impossible d’enregistrer les préférences de cookies.", error);
      setStorageError("Impossible d'enregistrer votre choix sur cet appareil. Veuillez vérifier les paramètres de stockage de votre navigateur et réessayer.");
    }
  };

  if (isOpen !== true) return null;

  return (
    <section className="cookie-consent" role="dialog" aria-modal="false" aria-labelledby="cookie-consent-title">
      <h2 id="cookie-consent-title">Vos préférences de cookies</h2>
      <p>Les cookies nécessaires assurent le fonctionnement du site. Vous pouvez accepter, refuser ou personnaliser les cookies non essentiels.</p>
      {storageError && <p className="cookie-consent__error" role="alert">{storageError}</p>}
      {customizing ? (
        <div className="cookie-consent__options">
          <p><strong>Cookies strictement nécessaires</strong><br />Toujours actifs pour le fonctionnement et la sécurité du site.</p>
          <label><input type="checkbox" checked={analytics} onChange={(event) => setAnalytics(event.target.checked)} /> Mesure d'audience</label>
          <label><input type="checkbox" checked={advertising} onChange={(event) => setAdvertising(event.target.checked)} /> Cookies publicitaires</label>
          <div className="cookie-consent__actions">
            <button type="button" onClick={() => savePreferences({ analytics, advertising })}>Enregistrer mes choix</button>
            <button type="button" className="cookie-consent__secondary" onClick={() => savePreferences({ analytics: false, advertising: false })}>Tout refuser</button>
          </div>
        </div>
      ) : (
        <div className="cookie-consent__actions">
          <button type="button" onClick={() => savePreferences({ analytics: true, advertising: true })}>Tout accepter</button>
          <button type="button" className="cookie-consent__secondary" onClick={() => savePreferences({ analytics: false, advertising: false })}>Tout refuser</button>
          <button type="button" className="cookie-consent__secondary" onClick={() => setCustomizing(true)}>Personnaliser</button>
        </div>
      )}
    </section>
  );
}
