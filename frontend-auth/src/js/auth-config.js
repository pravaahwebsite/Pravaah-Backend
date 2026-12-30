const isLocal = ["localhost", "127.0.0.1"].includes(location.hostname);

export const apiBaseUrl = isLocal ? "http://localhost:8000" : "";

// Copy the web app values from Firebase Project settings → General → Your apps.
export const firebaseConfig = {
  apiKey: "",
  authDomain: "",
  projectId: "",
  appId: "",
};
