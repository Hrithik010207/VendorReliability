/**
 * Direct Google OAuth 2.0 Service (Google Identity Services) for VendorIQ
 * Uses Google's official OAuth popup directly — no Firebase dependency.
 */

const STORAGE_KEY = "vendor_iq_google_client_id";

interface GoogleTokenResponse {
  access_token?: string;
  error?: string;
  error_description?: string;
}

interface GoogleTokenClient {
  requestAccessToken: (overrideConfig?: { prompt?: string }) => void;
}

declare global {
  interface Window {
    google?: {
      accounts?: {
        oauth2?: {
          initTokenClient: (config: {
            client_id: string;
            scope: string;
            prompt?: string;
            callback: (response: GoogleTokenResponse) => void;
            error_callback?: (error: { type?: string; message?: string }) => void;
          }) => GoogleTokenClient;
        };
      };
    };
  }
}

export function getStoredGoogleClientId(): string | null {
  // 1. Check Vite environment variable
  const envClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID?.trim();
  if (envClientId) {
    return envClientId;
  }

  // 2. Check localStorage override (for runtime configuration)
  try {
    const saved = localStorage.getItem(STORAGE_KEY)?.trim();
    if (saved) return saved;
  } catch {
    // ignore storage errors
  }

  return null;
}

export function saveGoogleClientId(clientId: string): void {
  try {
    localStorage.setItem(STORAGE_KEY, clientId.trim());
  } catch {
    // ignore storage errors
  }
}

export function clearGoogleClientId(): void {
  try {
    localStorage.removeItem(STORAGE_KEY);
  } catch {
    // ignore storage errors
  }
}

function waitForGoogleScript(timeoutMs = 8000): Promise<void> {
  return new Promise((resolve, reject) => {
    if (window.google?.accounts?.oauth2) {
      resolve();
      return;
    }

    // Inject script if not already present in DOM
    if (!document.querySelector('script[src="https://accounts.google.com/gsi/client"]')) {
      const script = document.createElement("script");
      script.src = "https://accounts.google.com/gsi/client";
      script.async = true;
      script.defer = true;
      document.head.appendChild(script);
    }

    const start = Date.now();
    const timer = window.setInterval(() => {
      if (window.google?.accounts?.oauth2) {
        window.clearInterval(timer);
        resolve();
      } else if (Date.now() - start > timeoutMs) {
        window.clearInterval(timer);
        reject(new Error("GOOGLE_SCRIPT_LOAD_FAILED"));
      }
    }, 100);
  });
}

/**
 * Opens Google's official OAuth 2.0 account picker popup and returns a
 * Google-issued access token to be verified server-side by FastAPI.
 */
export async function signInWithGoogleOAuth(): Promise<{
  accessToken: string;
  clientId: string;
}> {
  const clientId = getStoredGoogleClientId();
  if (!clientId) {
    throw new Error("GOOGLE_OAUTH_NOT_CONFIGURED");
  }

  await waitForGoogleScript();

  const oauth2 = window.google?.accounts?.oauth2;
  if (!oauth2) {
    throw new Error("GOOGLE_SCRIPT_LOAD_FAILED");
  }

  return new Promise((resolve, reject) => {
    const tokenClient = oauth2.initTokenClient({
      client_id: clientId,
      scope: "openid email profile",
      prompt: "select_account",
      callback: (response: GoogleTokenResponse) => {
        if (response.error) {
          reject(new Error(response.error_description || response.error));
          return;
        }
        if (!response.access_token) {
          reject(new Error("Google did not return an access token."));
          return;
        }
        resolve({ accessToken: response.access_token, clientId });
      },
      error_callback: (err) => {
        if (err?.type === "popup_closed") {
          reject(new Error("POPUP_CLOSED"));
          return;
        }
        if (err?.type === "popup_failed_to_open") {
          reject(new Error("Popup blocked by browser. Please allow popups for this site."));
          return;
        }
        reject(new Error(err?.message || "Google Sign-In failed."));
      },
    });

    tokenClient.requestAccessToken({ prompt: "select_account" });
  });
}
