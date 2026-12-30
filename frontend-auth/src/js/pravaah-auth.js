import { apiBaseUrl, firebaseConfig } from "./auth-config.js";

const trigger = document.querySelector("#pravaah-sign-in");
const dialog = document.querySelector("#pravaah-auth");
const form = dialog.querySelector("form");
const modes = [...dialog.querySelectorAll("[data-mode]")];
const password = form.elements.password;
const username = form.elements.username;
const submit = form.querySelector("button[type=submit]");
const google = dialog.querySelector(".auth-google");
const signOut = dialog.querySelector(".auth-sign-out");
const status = dialog.querySelector(".auth-status");
const sessionKey = "pravaah.authToken";
let mode = "login";
let pendingGoogleToken;
let user;
let googleAuth;

const configReady = Object.values(firebaseConfig).every(Boolean);
const googleSdk = configReady ? (async () => {
  const cdn = "https://www.gstatic.com/firebasejs/13.5.1";
  const [{ initializeApp }, sdk] = await Promise.all([
    import(`${cdn}/firebase-app.js`),
    import(`${cdn}/firebase-auth.js`),
  ]);
  googleAuth = sdk.getAuth(initializeApp(firebaseConfig, "pravaah-web"));
  await sdk.setPersistence(googleAuth, sdk.inMemoryPersistence);
  return sdk;
})().catch(() => null) : null;

async function request(path, body, token) {
  if (!apiBaseUrl) throw new Error("The backend URL still needs to be configured.");
  const headers = {};
  if (body) headers["Content-Type"] = "application/json";
  if (token) headers.Authorization = `Bearer ${token}`;
  let response;
  try {
    response = await fetch(apiBaseUrl + path, {
      method: body ? "POST" : "GET",
      headers,
      body: body ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new Error("Could not reach the PRAVAAH backend.");
  }
  const result = await response.json();
  if (!response.ok) {
    const message = result.detail === "Duplicate or invalid reference"
      ? "That username or email is already in use."
      : typeof result.detail === "string" ? result.detail
        : result.detail?.[0]?.msg || "Sign-in failed.";
    throw Object.assign(new Error(message), { status: response.status });
  }
  return result;
}

function render() {
  const registering = mode === "register";
  const choosing = mode === "google";
  dialog.querySelector("h2").textContent = user ? "Your account" : choosing ? "Choose a username" : "Welcome to PRAVAAH";
  dialog.querySelector(".auth-description").textContent = user
    ? `Signed in as ${user.username}`
    : choosing ? "Choose the username for your new PRAVAAH account." : "Sign in or create an account.";
  modes.forEach((button) => button.setAttribute("aria-pressed", String(mode === button.dataset.mode)));
  dialog.querySelector(".auth-modes").hidden = Boolean(user) || choosing;
  form.hidden = Boolean(user);
  for (const name of ["name", "email"]) {
    form.elements[name].disabled = !registering;
    form.elements[name].closest("label").hidden = !registering;
  }
  password.disabled = choosing;
  password.closest("label").hidden = choosing;
  password.autocomplete = registering ? "new-password" : "current-password";
  submit.textContent = registering ? "Create account" : choosing ? "Finish sign-up" : "Sign in";
  dialog.querySelector(".auth-divider").hidden = Boolean(user) || choosing;
  google.hidden = Boolean(user) || choosing;
  signOut.hidden = !user;
  trigger.textContent = user ? "Account" : "Sign in";
}

function finish(result) {
  sessionStorage.setItem(sessionKey, result.access_token);
  user = result.user;
  pendingGoogleToken = undefined;
  form.reset();
  render();
  dialog.close();
}

function busy(value) {
  for (const button of [...modes, google, submit, signOut]) button.disabled = value;
}

trigger.addEventListener("click", () => {
  status.textContent = "";
  render();
  dialog.showModal();
});
dialog.querySelector(".auth-close").addEventListener("click", () => dialog.close());
dialog.addEventListener("close", () => {
  pendingGoogleToken = undefined;
  mode = "login";
  form.reset();
});
modes.forEach((button) => button.addEventListener("click", () => {
  mode = button.dataset.mode;
  status.textContent = "";
  render();
}));

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  status.textContent = "";
  busy(true);
  try {
    if (mode === "google") {
      finish(await request("/api/auth/google", { id_token: pendingGoogleToken, username: username.value.trim() }));
    } else {
      finish(await request(`/api/auth/${mode}`, Object.fromEntries(new FormData(form))));
    }
  } catch (error) {
    status.textContent = error.message;
  } finally {
    busy(false);
  }
});

google.addEventListener("click", async () => {
  status.textContent = "";
  if (!apiBaseUrl || !configReady) {
    status.textContent = "Google sign-in needs the Firebase web settings and backend URL.";
    return;
  }
  busy(true);
  try {
    const sdk = await googleSdk;
    if (!sdk) throw new Error("Could not load Google sign-in. Reload and try again.");
    const { user: googleUser } = await sdk.signInWithPopup(googleAuth, new sdk.GoogleAuthProvider());
    pendingGoogleToken = await googleUser.getIdToken();
    try {
      finish(await request("/api/auth/google", { id_token: pendingGoogleToken }));
    } catch (error) {
      if (error.status !== 422 || error.message !== "Choose a username") throw error;
      mode = "google";
      render();
      username.focus();
    }
  } catch (error) {
    status.textContent = error.code === "auth/unauthorized-domain"
      ? "Add this site's hostname to Firebase Authorized domains."
      : error.code === "auth/popup-closed-by-user" ? "The Google sign-in window was closed."
        : error.message;
  } finally {
    busy(false);
  }
});

signOut.addEventListener("click", async () => {
  sessionStorage.removeItem(sessionKey);
  user = undefined;
  mode = "login";
  render();
  dialog.close();
  const sdk = await googleSdk;
  if (sdk) await sdk.signOut(googleAuth).catch(() => {});
});

const token = sessionStorage.getItem(sessionKey);
if (token) {
  request("/api/me", undefined, token).then((profile) => {
    user = profile;
    render();
  }).catch((error) => {
    if ([401, 403].includes(error.status)) sessionStorage.removeItem(sessionKey);
  });
}
