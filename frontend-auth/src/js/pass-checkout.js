import { request, sessionKey } from "./pravaah-auth.js?v=12";

const dialog = document.querySelector("#pass-checkout");
const launch = document.querySelector("#open-pass-checkout");
const form = dialog.querySelector("form");
const pass = form.elements.passType;
const count = form.elements.participantCount;
const dayList = dialog.querySelector("#checkout-days");
const eventList = dialog.querySelector("#checkout-events");
const people = dialog.querySelector("#checkout-participants");
const status = dialog.querySelector("#checkout-status");
const total = dialog.querySelector("#checkout-total");
const submit = dialog.querySelector("button[type=submit]");
let catalog;
let profile;
let previousRequest;
let razorpayLoader;

function checkedDays() {
  return [...dayList.querySelectorAll("input:checked")].map((item) => Number(item.value));
}

function chosenEvents() {
  const events = {};
  for (const input of eventList.querySelectorAll("input:checked")) {
    (events[input.dataset.day] ??= []).push(input.value);
  }
  return events;
}

function checkbox(label, value, parent) {
  const item = document.createElement("label");
  const input = document.createElement("input");
  input.type = "checkbox";
  input.value = value;
  item.append(input, label);
  parent.append(item);
  return input;
}

function updateTotal() {
  const policy = catalog.passes[pass.value];
  const days = checkedDays();
  const amount = policy.price ?? days.reduce((sum, day) => sum + policy.prices[day], 0);
  total.textContent = catalog.student ? "Free IITBBS registration" : `Total ₹${amount * (Number(count.value) || 0)}`;
  const noStudentStarnite = catalog.student && pass.value === "Starnite Pass";
  submit.disabled = !days.length || noStudentStarnite || (!catalog.student && !catalog.razorpay_ready);
  submit.textContent = catalog.student ? "Register" : "Continue to Razorpay";
  status.textContent = noStudentStarnite ? "IITBBS students need no Starnite registration."
    : !catalog.student && !catalog.razorpay_ready ? "Razorpay test checkout is awaiting configuration." : "";
}

function renderEvents() {
  const chosen = chosenEvents();
  eventList.replaceChildren();
  const policy = catalog.passes[pass.value];
  for (const day of checkedDays()) {
    const names = catalog.events[day];
    if (!names.length || pass.value === "Starnite Pass") continue;
    const section = document.createElement("details");
    section.open = true;
    const heading = document.createElement("summary");
    heading.textContent = `Day ${day} events${policy.select_events ? "" : " · Spectator access"}`;
    section.append(heading);
    for (const name of names) {
      if (policy.select_events) {
        const input = checkbox(name, name, section);
        input.dataset.day = day;
        input.checked = chosen[day]?.includes(name) ?? false;
      } else {
        const item = document.createElement("p");
        item.textContent = name;
        section.append(item);
      }
    }
    eventList.append(section);
  }
  updateTotal();
}

function renderDays() {
  dayList.replaceChildren();
  eventList.replaceChildren();
  const policy = catalog.passes[pass.value];
  for (const day of policy.days ?? Object.keys(policy.prices)) {
    const price = policy.prices && !catalog.student ? ` · ₹${policy.prices[day]}` : "";
    const input = checkbox(`Day ${day}${price}`, day, dayList);
    input.checked = Boolean(policy.days);
    input.disabled = Boolean(policy.days);
  }
  renderEvents();
}

function renderPeople() {
  const target = Math.max(1, Math.min(catalog.max_participants, Number(count.value) || 1));
  while (people.children.length > target) people.lastElementChild.remove();
  while (people.children.length < target) {
    const number = people.children.length + 1;
    const group = document.createElement("fieldset");
    const legend = document.createElement("legend");
    legend.textContent = `Participant ${number}`;
    group.append(legend);
    for (const [field, label, type] of [
      ["name", "Full name", "text"], ["email", "Email", "email"],
      ["phone", "Phone", "tel"], ["college", "College", "text"],
    ]) {
      const wrapper = document.createElement("label");
      const input = document.createElement("input");
      input.dataset.field = field;
      input.type = type;
      input.maxLength = field === "email" ? 254 : 120;
      input.required = true;
      if (number === 1) input.value = profile[field] || "";
      if (catalog.student && field === "email") input.readOnly = true;
      wrapper.append(label, input);
      group.append(wrapper);
    }
    people.append(group);
  }
  updateTotal();
}

function loadRazorpay() {
  if (window.Razorpay) return Promise.resolve(window.Razorpay);
  razorpayLoader ??= new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.src = "https://checkout.razorpay.com/v1/checkout.js";
    script.onload = () => window.Razorpay ? resolve(window.Razorpay) : reject(new Error("Razorpay Checkout is unavailable."));
    script.onerror = () => reject(new Error("Could not load Razorpay Checkout."));
    document.head.append(script);
  }).catch((error) => {
    razorpayLoader = undefined;
    throw error;
  });
  return razorpayLoader;
}

launch.addEventListener("click", async () => {
  const token = sessionStorage.getItem(sessionKey);
  if (!token) {
    document.querySelector("#pravaah-sign-in").click();
    return;
  }
  launch.disabled = true;
  try {
    [catalog, profile] = await Promise.all([
      request("/api/passes/catalog", undefined, token),
      request("/api/me", undefined, token),
    ]);
    const selected = document.querySelector(".pass-tower-card.selected")?.dataset.name;
    const currentPass = selected || pass.value;
    pass.replaceChildren(...Object.keys(catalog.passes).map((name) => new Option(name, name)));
    if (catalog.passes[currentPass]) pass.value = currentPass;
    count.max = catalog.max_participants;
    count.value = 1;
    count.disabled = catalog.student;
    people.replaceChildren();
    renderDays();
    renderPeople();
    dialog.showModal();
  } catch (error) {
    document.querySelector("#checkout-open-status").textContent = error.message;
  } finally {
    launch.disabled = false;
  }
});

dialog.querySelector(".auth-close").addEventListener("click", () => dialog.close());
pass.addEventListener("change", renderDays);
count.addEventListener("change", renderPeople);
dayList.addEventListener("change", renderEvents);

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const token = sessionStorage.getItem(sessionKey);
  const selection = {
    pass_type: pass.value,
    days: checkedDays(),
    events: chosenEvents(),
    participants: [...people.children].map((group) => Object.fromEntries(
      [...group.querySelectorAll("input")].map((input) => [input.dataset.field, input.value.trim()])
    )),
  };
  const fingerprint = JSON.stringify(selection);
  if (previousRequest?.fingerprint !== fingerprint) {
    previousRequest = { fingerprint, id: crypto.randomUUID() };
  }
  submit.disabled = true;
  status.textContent = "Preparing checkout…";
  try {
    const Razorpay = catalog.student ? null : await loadRazorpay();
    const order = await request("/api/passes/checkout", { checkout_id: previousRequest.id, ...selection }, token);
    if (order.status === "approved") {
      location.assign("profile.html");
      return;
    }
    const checkout = new Razorpay({
      key: order.key_id,
      order_id: order.order_id,
      amount: order.amount,
      currency: order.currency,
      name: "PRAVAAH",
      description: selection.pass_type,
      prefill: { name: profile.name, email: profile.email, contact: profile.phone || "" },
      theme: { color: "#22d3ee" },
      handler: async (payment) => {
        try {
          await request("/api/payments/verify", payment, token);
          location.assign("profile.html");
        } catch {
          document.querySelector("#checkout-open-status").textContent =
            "Payment confirmation is pending. Check your Profile for updates before paying again.";
        }
      },
    });
    // Close the native dialog before opening the Razorpay overlay.
    dialog.close();
    checkout.open();
  } catch (error) {
    status.textContent = error.message;
  } finally {
    submit.disabled = false;
  }
});
