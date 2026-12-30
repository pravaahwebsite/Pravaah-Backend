const contactPath = 'contact.html';
const seniorsPath = 'our-seniors.html';
const currentPage = location.pathname.split('/').pop();
const onContactPage = [contactPath, seniorsPath].includes(currentPage);

function links() {
  const group = document.createElement('div');
  group.className = 'contact-menu-links';
  for (const [path, name, description] of [
    [contactPath, 'Contact Us', 'Get in touch with the fest team'],
    [seniorsPath, 'Our Seniors', 'Meet the people who built PRAVAAH'],
  ]) {
    const link = document.createElement('a');
    link.href = path;
    if (currentPage === path) link.setAttribute('aria-current', 'page');
    const label = document.createElement('span');
    label.textContent = name;
    const detail = document.createElement('small');
    detail.textContent = description;
    link.append(label, detail);
    group.append(link);
  }
  return group;
}

function decorateToggle(toggle) {
  toggle.innerHTML = `<span>Contact Us</span>
    <svg class="contact-menu-chevron" aria-hidden="true" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="m4 6 4 4 4-4"/></svg>`;
}

function desktopMenu(nav) {
  const contact = nav.querySelector(`a[href="${contactPath}"]`);
  if (!contact) return;
  const seniors = nav.querySelector(`a[href="${seniorsPath}"]`);
  const trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = `${contact.className} contact-menu-toggle`.trim();
  trigger.classList.toggle('active', onContactPage);
  decorateToggle(trigger);
  const panel = links();
  panel.id = 'contact-nav-dropdown';
  panel.classList.add('contact-menu-popover');
  panel.popover = 'auto';
  trigger.popoverTargetElement = panel;
  trigger.setAttribute('aria-expanded', 'false');
  panel.addEventListener('beforetoggle', (event) => {
    const opening = event.newState === 'open';
    trigger.setAttribute('aria-expanded', String(opening));
    if (!opening) return;
    const { left, bottom } = trigger.getBoundingClientRect();
    const width = Math.min(248, window.innerWidth - 24);
    panel.style.left = `${Math.max(12, Math.min(left, window.innerWidth - width - 12))}px`;
    panel.style.top = `${bottom + 8}px`;
  });
  window.addEventListener('resize', () => {
    if (panel.matches(':popover-open')) panel.hidePopover();
  });
  contact.replaceWith(trigger);
  if (seniors) {
    if (seniors.previousElementSibling?.classList.contains('nav-divider')) {
      seniors.previousElementSibling.remove();
    }
    (seniors.parentElement.tagName === 'LI' ? seniors.parentElement : seniors).remove();
  }
  document.body.append(panel);
}

function mobileMenu(nav) {
  const contact = nav.querySelector(`a[href="${contactPath}"]`);
  if (!contact) return;
  const seniors = nav.querySelector(`a[href="${seniorsPath}"]`);
  const group = document.createElement('details');
  group.className = 'contact-menu-mobile';
  group.open = onContactPage;
  const trigger = document.createElement('summary');
  trigger.className = 'contact-menu-toggle';
  decorateToggle(trigger);
  group.append(trigger, links());
  contact.replaceWith(group);
  seniors?.remove();
}

const desktop = document.querySelector('nav#nav, nav.cosmic-nav-wheel, .bs-navbar nav');
const mobile = document.querySelector('nav.side-menu-links');
if (desktop) desktopMenu(desktop);
if (mobile) mobileMenu(mobile);
