import { useEffect, useRef, useState } from "react";
import { useLocation } from "react-router-dom";
import { CONSENT_UPDATED_EVENT, readSavedPreferences } from "./CookieConsent";

const PIXEL_ID = "1055239207581843";
const PIXEL_SCRIPT_ID = "meta-pixel-script";

type Fbq = {
  (...args: unknown[]): void;
  callMethod?: (...args: unknown[]) => void;
  queue?: unknown[][];
  loaded?: boolean;
  version?: string;
};

declare global {
  interface Window {
    fbq?: Fbq;
    _fbq?: Fbq;
  }
}

let pixelInitialized = false;

function getFbq(): Fbq {
  if (!window.fbq) {
    const fbq: Fbq = (...args) => {
      if (fbq.callMethod) {
        fbq.callMethod(...args);
      } else {
        fbq.queue?.push(args);
      }
    };
    fbq.queue = [];
    fbq.loaded = true;
    fbq.version = "2.0";
    window.fbq = fbq;
    window._fbq = fbq;
  }

  if (!document.getElementById(PIXEL_SCRIPT_ID)) {
    const script = document.createElement("script");
    script.id = PIXEL_SCRIPT_ID;
    script.async = true;
    script.src = "https://connect.facebook.net/en_US/fbevents.js";
    document.head.appendChild(script);
  }

  return window.fbq;
}

export default function MetaPixel() {
  const { pathname, search } = useLocation();
  const [advertisingConsent, setAdvertisingConsent] = useState(false);
  const lastPageView = useRef<string | null>(null);

  useEffect(() => {
    const updateConsent = () => {
      try {
        setAdvertisingConsent(readSavedPreferences()?.advertising === true);
      } catch (error) {
        console.error("Impossible de lire le consentement publicitaire.", error);
        setAdvertisingConsent(false);
      }
    };

    window.addEventListener(CONSENT_UPDATED_EVENT, updateConsent);
    updateConsent();
    return () => window.removeEventListener(CONSENT_UPDATED_EVENT, updateConsent);
  }, []);

  useEffect(() => {
    if (!advertisingConsent) {
      if (pixelInitialized && window.fbq) {
        window.fbq("consent", "revoke");
      }
      lastPageView.current = null;
      return;
    }

    const fbq = getFbq();
    fbq("consent", "grant");
    if (!pixelInitialized) {
      fbq("init", PIXEL_ID);
      pixelInitialized = true;
    }

    const page = `${pathname}${search}`;
    if (lastPageView.current !== page) {
      fbq("track", "PageView");
      lastPageView.current = page;
    }
  }, [advertisingConsent, pathname, search]);

  return null;
}
