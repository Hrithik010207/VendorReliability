/**
 * Firebase Authentication Service for VendorIQ Platform
 * Enables real Google OAuth popup authentication for SaaS deployment.
 */
import { initializeApp, getApps, getApp, FirebaseApp } from "@firebase/app";
import { getAuth, GoogleAuthProvider, signInWithPopup, Auth, UserCredential } from "@firebase/auth";

export interface FirebaseConfig {
  apiKey: string;
  authDomain: string;
  projectId: string;
  storageBucket?: string;
  messagingSenderId?: string;
  appId?: string;
}

export function getStoredFirebaseConfig(): FirebaseConfig | null {
  // 1. Check environment variables (Vite)
  if (import.meta.env.VITE_FIREBASE_API_KEY && import.meta.env.VITE_FIREBASE_AUTH_DOMAIN) {
    return {
      apiKey: import.meta.env.VITE_FIREBASE_API_KEY,
      authDomain: import.meta.env.VITE_FIREBASE_AUTH_DOMAIN,
      projectId: import.meta.env.VITE_FIREBASE_PROJECT_ID || "",
      storageBucket: import.meta.env.VITE_FIREBASE_STORAGE_BUCKET || "",
      messagingSenderId: import.meta.env.VITE_FIREBASE_MESSAGING_SENDER_ID || "",
      appId: import.meta.env.VITE_FIREBASE_APP_ID || "",
    };
  }

  // 2. Check localStorage for user-provided SaaS config
  try {
    const saved = localStorage.getItem("vendor_iq_firebase_config");
    if (saved) {
      const parsed = JSON.parse(saved);
      if (parsed.apiKey && parsed.authDomain) {
        return parsed;
      }
    }
  } catch (e) {}

  return null;
}

export function saveFirebaseConfig(config: FirebaseConfig): void {
  try {
    localStorage.setItem("vendor_iq_firebase_config", JSON.stringify(config));
  } catch (e) {}
}

let appInstance: FirebaseApp | null = null;
let authInstance: Auth | null = null;

export function getFirebaseAuth(): Auth | null {
  const config = getStoredFirebaseConfig();
  if (!config || !config.apiKey) return null;

  try {
    if (!getApps().length) {
      appInstance = initializeApp(config);
    } else {
      appInstance = getApp();
    }
    if (!authInstance && appInstance) {
      authInstance = getAuth(appInstance);
    }
    return authInstance;
  } catch (err) {
    console.error("Failed to initialize Firebase Auth:", err);
    return null;
  }
}

/**
 * Triggers real Google Sign-In with Firebase popup window.
 * The browser opens Google's authentic login prompt where users can
 * authenticate with their own real Google/Gmail accounts.
 */
export async function signInWithFirebaseGoogle(): Promise<{
  email: string;
  displayName: string;
  photoURL?: string;
  uid: string;
  idToken: string;
}> {
  const auth = getFirebaseAuth();
  if (!auth) {
    throw new Error("FIREBASE_NOT_CONFIGURED");
  }

  const provider = new GoogleAuthProvider();
  provider.setCustomParameters({ prompt: "select_account" });

  const result: UserCredential = await signInWithPopup(auth, provider);
  const user = result.user;
  const idToken = await user.getIdToken();

  return {
    email: user.email || "",
    displayName: user.displayName || user.email?.split("@")[0] || "User",
    photoURL: user.photoURL || undefined,
    uid: user.uid,
    idToken,
  };
}

