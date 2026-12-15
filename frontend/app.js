const photos = [
  { image: 'https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?auto=format&fit=crop&w=1500&q=85', place: 'Parque Nacional Serengeti', country: 'Tanzania' },
  { image: 'https://images.unsplash.com/photo-1516483638261-f4dbaf036963?auto=format&fit=crop&w=1500&q=85', place: 'Cinque Terre', country: 'Italia' },
  { image: 'https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=1500&q=85', place: 'Lago di Braies', country: 'Dolomitas, Italia' },
  { image: 'https://images.unsplash.com/photo-1500530855697-b586d89ba3ee?auto=format&fit=crop&w=1500&q=85', place: 'Valle de Cocora', country: 'Quindío, Colombia' }
];
const destinationCards = [
  ['Patagonia', 'Chile y Argentina', 'photo-1464822759023-fed622ff2c3b'],
  ['Costa Amalfitana', 'Italia', 'photo-1516483638261-f4dbaf036963'],
  ['Valle de Cocora', 'Colombia', 'photo-1516026672322-bc52d61a55d5'],
  ['Santorini', 'Grecia', 'photo-1533105079780-92b9be482077']
];
const destinationCities = {
  'Alemania': ['Berlín', 'Múnich', 'Hamburgo', 'Colonia', 'Fráncfort'],
  'Argentina': ['Buenos Aires', 'Mendoza', 'Córdoba', 'Bariloche', 'Ushuaia'],
  'Australia': ['Sídney', 'Melbourne', 'Brisbane', 'Perth', 'Adelaida'],
  'Austria': ['Viena', 'Salzburgo', 'Innsbruck', 'Graz'],
  'Bélgica': ['Bruselas', 'Brujas', 'Gante', 'Amberes'],
  'Bolivia': ['La Paz', 'Sucre', 'Santa Cruz de la Sierra', 'Uyuni'],
  'Brasil': ['Río de Janeiro', 'São Paulo', 'Salvador', 'Brasilia', 'Foz de Iguazú'],
  'Canadá': ['Toronto', 'Vancouver', 'Montreal', 'Quebec', 'Ottawa'],
  'Chile': ['Santiago', 'Valparaíso', 'San Pedro de Atacama', 'Puerto Varas', 'Punta Arenas'],
  'China': ['Pekín', 'Shanghái', 'Xi’an', 'Chengdu', 'Hong Kong'],
  'Colombia': ['Bogotá', 'Medellín', 'Cali', 'Cartagena', 'Santa Marta', 'Barranquilla', 'San Andrés', 'Bucaramanga', 'Pereira'],
  'Corea del Sur': ['Seúl', 'Busan', 'Incheon', 'Gyeongju', 'Jeju'],
  'Costa Rica': ['San José', 'La Fortuna', 'Monteverde', 'Tamarindo', 'Puerto Viejo'],
  'Cuba': ['La Habana', 'Varadero', 'Trinidad', 'Santiago de Cuba'],
  'Egipto': ['El Cairo', 'Alejandría', 'Luxor', 'Asuán', 'Giza'],
  'Emiratos Árabes Unidos': ['Dubái', 'Abu Dabi', 'Sharjah'],
  'Ecuador': ['Quito', 'Guayaquil', 'Cuenca', 'Baños', 'Galápagos'],
  'España': ['Madrid', 'Barcelona', 'Sevilla', 'Valencia', 'Granada', 'Málaga', 'Bilbao'],
  'Estados Unidos': ['Nueva York', 'Los Ángeles', 'Miami', 'San Francisco', 'Chicago', 'Las Vegas', 'Washington'],
  'Francia': ['París', 'Lyon', 'Niza', 'Marsella', 'Burdeos', 'Estrasburgo'],
  'Grecia': ['Atenas', 'Santorini', 'Míkonos', 'Creta', 'Tesalónica'],
  'India': ['Nueva Delhi', 'Jaipur', 'Agra', 'Mumbai', 'Varanasi'],
  'Indonesia': ['Bali', 'Yakarta', 'Yogyakarta', 'Lombok', 'Ubud'],
  'Irlanda': ['Dublín', 'Cork', 'Galway', 'Killarney'],
  'Islandia': ['Reikiavik', 'Vik', 'Akureyri', 'Selfoss'],
  'Italia': ['Roma', 'Venecia', 'Florencia', 'Milán', 'Nápoles', 'Bolonia', 'Cinque Terre'],
  'Japón': ['Tokio', 'Kioto', 'Osaka', 'Hiroshima', 'Sapporo', 'Nara'],
  'Marruecos': ['Marrakech', 'Fez', 'Casablanca', 'Tánger', 'Chefchaouen'],
  'México': ['Ciudad de México', 'Cancún', 'Oaxaca', 'Guadalajara', 'Mérida', 'Puebla'],
  'Noruega': ['Oslo', 'Bergen', 'Tromsø', 'Stavanger'],
  'Nueva Zelanda': ['Auckland', 'Queenstown', 'Wellington', 'Christchurch', 'Rotorua'],
  'Países Bajos': ['Ámsterdam', 'Róterdam', 'La Haya', 'Utrecht'],
  'Panamá': ['Ciudad de Panamá', 'Bocas del Toro', 'Boquete', 'Colón'],
  'Perú': ['Lima', 'Cusco', 'Arequipa', 'Iquitos', 'Machu Picchu'],
  'Portugal': ['Lisboa', 'Oporto', 'Sintra', 'Faro', 'Coímbra'],
  'Reino Unido': ['Londres', 'Edimburgo', 'Manchester', 'Liverpool', 'Oxford'],
  'República Dominicana': ['Santo Domingo', 'Punta Cana', 'Puerto Plata', 'Samaná'],
  'Sudáfrica': ['Ciudad del Cabo', 'Johannesburgo', 'Durban', 'Pretoria'],
  'Suecia': ['Estocolmo', 'Gotemburgo', 'Malmö', 'Uppsala'],
  'Suiza': ['Zúrich', 'Ginebra', 'Lucerna', 'Interlaken', 'Berna'],
  'Tailandia': ['Bangkok', 'Chiang Mai', 'Phuket', 'Krabi', 'Pattaya'],
  'Turquía': ['Estambul', 'Capadocia', 'Antalya', 'Esmirna', 'Ankara'],
  'Uruguay': ['Montevideo', 'Punta del Este', 'Colonia del Sacramento', 'Piriápolis'],
  'Venezuela': ['Caracas', 'Mérida', 'Margarita', 'Maracaibo', 'Canaima']
};
const normalizePlace = value => String(value || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLocaleLowerCase('es');
const countryCodes = 'AD AE AF AG AI AL AM AO AQ AR AS AT AU AW AX AZ BA BB BD BE BF BG BH BI BJ BL BM BN BO BQ BR BS BT BV BW BY BZ CA CC CD CF CG CH CI CK CL CM CN CO CR CU CV CW CX CY CZ DE DJ DK DM DO DZ EC EE EG EH ER ES ET FI FJ FK FM FO FR GA GB GD GE GF GG GH GI GL GM GN GP GQ GR GS GT GU GW GY HK HM HN HR HT HU ID IE IL IM IN IO IQ IR IS IT JE JM JO JP KE KG KH KI KM KN KP KR KW KY KZ LA LB LC LI LK LR LS LT LU LV LY MA MC MD ME MF MG MH MK ML MM MN MO MP MQ MR MS MT MU MV MW MX MY MZ NA NC NE NF NG NI NL NO NP NR NU NZ OM PA PE PF PG PH PK PL PM PN PR PS PT PW PY QA RE RO RS RU RW SA SB SC SD SE SG SH SI SJ SK SL SM SN SO SR SS ST SV SX SY SZ TC TD TF TG TH TJ TK TL TM TN TO TR TT TV TW TZ UA UG UM US UY UZ VA VC VE VG VI VN VU WF WS YE YT ZA ZM ZW'.split(' ');
const countryDisplayNames = typeof Intl.DisplayNames === 'function' ? new Intl.DisplayNames(['es'], { type: 'region' }) : null;
const countryNames = (countryDisplayNames ? countryCodes.map(code => countryDisplayNames.of(code)).filter(name => name && !countryCodes.includes(name)) : Object.keys(destinationCities)).sort((a, b) => a.localeCompare(b, 'es'));

const app = document.querySelector('#app');
const savedTheme = (() => { try { return localStorage.getItem('travelsnap-theme') === 'dark' ? 'dark' : 'light'; } catch { return 'light'; } })();
document.documentElement.dataset.theme = savedTheme;
function themeToggleMarkup() {
  const dark = document.documentElement.dataset.theme === 'dark';
  return `<button class="theme-toggle" type="button" data-theme-toggle aria-label="Cambiar a modo ${dark ? 'claro' : 'oscuro'}" aria-pressed="${dark}">${dark ? '☀ Claro' : '☾ Oscuro'}</button>`;
}
function setTheme(theme) {
  const next = theme === 'dark' ? 'dark' : 'light';
  document.documentElement.dataset.theme = next;
  try { localStorage.setItem('travelsnap-theme', next); } catch { /* La preferencia también funciona durante la sesión actual. */ }
  document.querySelectorAll('[data-theme-toggle]').forEach(button => {
    const dark = next === 'dark';
    button.textContent = dark ? '☀ Claro' : '☾ Oscuro';
    button.setAttribute('aria-label', `Cambiar a modo ${dark ? 'claro' : 'oscuro'}`);
    button.setAttribute('aria-pressed', String(dark));
  });
}
let user = null;
let posts = [];
let suggestions = [];
let notifications = [];
let unreadNotificationCount = 0;
let activeTab = 'feed';
let searchTerm = '';
let notificationsOpen = false;
let slide = 0;
let toastTimer;
let searchTimer;
let notificationTimer;
let nextCursor = null;
let selectedProfile = null;
let loadingMore = false;
let discoveryType = 'trends';
let discoveryQuery = '';
let discoveryResults = [];
let chatThreads = [];
let chatMessages = [];
let selectedChatHandle = null;
let chatPollTimer;

async function api(path, { method = 'GET', body } = {}) {
  const options = { method, credentials: 'same-origin', headers: {} };
  if (body !== undefined) {
    options.headers['Content-Type'] = 'application/json';
    options.body = JSON.stringify(body);
  }
  const response = await fetch(path, options);
  let data = {};
  try { data = await response.json(); } catch { /* empty response */ }
  if (!response.ok) {
    const error = new Error(data.error || 'No se pudo completar la solicitud.');
    error.status = response.status;
    throw error;
  }
  return data;
}

function esc(value = '') {
  return String(value).replace(/[&<>"']/g, char => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[char]);
}

function newRequestKey() {
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  return Array.from(bytes, byte => byte.toString(16).padStart(2, '0')).join('');
}

function avatar(url, name) {
  return url ? `<img class="avatar" src="${esc(url)}" alt="" />` : `<span class="avatar">${esc((name || 'V').split(' ').map(x => x[0]).slice(0, 2).join('').toUpperCase())}</span>`;
}

function notificationText(item) {
  const action = { follow: 'empezó a seguirte', like: 'le dio me gusta a tu publicación', comment: 'comentó tu publicación', share: 'te compartió una publicación' }[item.type] || 'tuvo actividad contigo';
  return `${item.actor_name} ${action}${item.post_title ? `: “${item.post_title}”` : ''}`;
}

function notificationDate(value) {
  const date = new Date(`${value.replace(' ', 'T')}Z`);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString('es-CO', { dateStyle: 'short', timeStyle: 'short' });
}

function notificationItemsHtml() {
  if (!notifications.length) return '<p class="notification-empty">Todavía no tienes notificaciones.</p>';
  return notifications.map(item => `<button type="button" class="notification-item ${item.read_at ? '' : 'unread'}" data-notification-id="${esc(item.id)}" data-notification-post="${esc(item.post_id || '')}" data-notification-type="${esc(item.type)}">${avatar(item.actor_avatar, item.actor_name)}<span class="notification-dot" aria-hidden="true"></span><span class="notification-copy"><strong>${esc(notificationText(item))}</strong><small>${esc(notificationDate(item.created_at))}</small></span></button>`).join('');
}

function notificationControl() {
  return `<div class="notification-area"><button class="notification-trigger" type="button" data-notifications aria-expanded="${notificationsOpen}" aria-label="Notificaciones${unreadNotificationCount ? `, ${unreadNotificationCount} sin leer` : ''}"><span aria-hidden="true">🔔</span><span class="notification-label">Notificaciones</span><span class="notification-badge" data-notification-count ${unreadNotificationCount ? '' : 'hidden'}>${unreadNotificationCount > 99 ? '99+' : unreadNotificationCount}</span></button>${notificationsOpen ? `<section class="notification-panel" aria-label="Notificaciones"><div class="notification-panel-head"><strong>Notificaciones</strong>${unreadNotificationCount ? `<button type="button" data-mark-all-read>Marcar todo leído</button>` : ''}</div><div class="notification-list" id="notificationList">${notificationItemsHtml()}</div><small class="notification-hint">Se actualizan automáticamente mientras usas TravelSnap.</small></section>` : ''}</div>`;
}

async function refreshNotifications() {
  if (!user) return;
  try {
    const result = await api('/api/notifications');
    notifications = result.notifications;
    unreadNotificationCount = result.unread_count;
    const badge = document.querySelector('[data-notification-count]');
    if (badge) {
      badge.textContent = unreadNotificationCount > 99 ? '99+' : unreadNotificationCount;
      badge.hidden = !unreadNotificationCount;
      badge.closest('button').setAttribute('aria-label', `Notificaciones${unreadNotificationCount ? `, ${unreadNotificationCount} sin leer` : ''}`);
    }
    const list = document.querySelector('#notificationList');
    if (list) list.innerHTML = notificationItemsHtml();
    const panelHead = document.querySelector('.notification-panel-head');
    if (panelHead) panelHead.innerHTML = `<strong>Notificaciones</strong>${unreadNotificationCount ? '<button type="button" data-mark-all-read>Marcar todo leído</button>' : ''}`;
  } catch { /* No interrumpimos la navegación si falla una actualización periódica. */ }
}

function notify(message) {
  const toast = document.querySelector('#toast');
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2500);
}

function renderLanding() {
  app.innerHTML = `<header class="nav"><a class="brand" href="#" aria-label="TravelSnap inicio"><span class="brand-mark">✳</span>travel<span style="font-weight:400">snap</span></a><div class="nav-right"><a class="nav-link" href="#destinos">Inspiración</a>${themeToggleMarkup()}<button class="btn btn-outline" data-auth="login">Iniciar sesión</button><button class="btn" data-auth="register">Crear cuenta</button></div></header>
  <div class="landing"><section class="hero"><div class="hero-copy"><span class="eyebrow">Una comunidad para viajeros</span><h1>El mundo,<br>desde <em>tu mirada.</em></h1><p>Guarda esos lugares que te cambiaron. Descubre tu próximo destino a través de las historias de quienes ya estuvieron ahí.</p><div class="hero-cta"><button class="btn" data-auth="register">Únete a TravelSnap <span aria-hidden="true">↗</span></button><button class="btn btn-outline" data-auth="login">Ya tengo cuenta</button></div><div class="hero-note">✦ &nbsp;Una foto puede inspirar el próximo viaje.</div></div>
  <div class="hero-visual"><img class="hero-image" id="heroImage" src="${photos[0].image}" alt="Paisaje de viaje en ${photos[0].place}"><div class="image-shade"></div><div class="photo-tag"><b>✳ &nbsp; Un mundo por descubrir</b>Inspiración de viajeros reales</div><div class="photo-caption"><small id="heroCountry">${photos[0].country}</small><strong id="heroPlace">${photos[0].place}</strong></div><div class="carousel-controls">${photos.map((_, i) => `<button class="carousel-dot ${i === 0 ? 'active' : ''}" data-slide="${i}" aria-label="Ver foto ${i + 1}"></button>`).join('')}</div></div></section>
  <section id="destinos"><div class="section-head"><div><span class="eyebrow">Ideas para tu próxima aventura</span><h2 class="serif">Un mundo ahí afuera</h2></div><span style="font-size:12px;color:#849087">Lugares que inspiran ✦</span></div><div class="destinations">${destinationCards.map(([city, country, id]) => `<div class="destination"><img loading="lazy" src="https://images.unsplash.com/${id}?auto=format&fit=crop&w=650&q=80" alt="${city}"><span><small>${country}</small>${city}</span></div>`).join('')}</div></section>
  <footer class="landing-footer"><span>© 2026 TravelSnap · Hecho para quienes siempre quieren ir más allá.</span><span>Tu próxima historia empieza con una foto. ✳</span></footer></div>`;
}

function postCarousel(post, detail = false) {
  const images = Array.isArray(post.images) && post.images.length ? post.images : [post.image];
  const imageClass = detail ? 'detail-image' : 'post-image';
  const controls = images.length > 1 ? `<button type="button" class="post-carousel-arrow previous" data-carousel-step="-1" aria-label="Imagen anterior">‹</button><span class="post-carousel-count" data-carousel-count>1 / ${images.length}</span><button type="button" class="post-carousel-arrow next" data-carousel-step="1" aria-label="Imagen siguiente">›</button>` : '';
  return `<div class="post-image-wrap post-carousel ${detail ? 'detail-carousel' : ''}" data-post-carousel data-images="${esc(JSON.stringify(images))}" data-index="0"><img class="${imageClass}" data-carousel-image src="${esc(images[0] || post.image)}" alt="${esc(post.title)}" loading="lazy">${controls}${detail ? '' : `<span class="post-location">⌖ &nbsp;${esc(post.city)}, ${esc(post.country)}</span>`}</div>`;
}

function postCard(post) {
  return `<article class="post-card" data-post-id="${esc(post.id)}"><div class="post-top">${avatar(post.avatar, post.name)}<div><button class="post-author link-button" data-open-profile="${esc(post.handle)}">${esc(post.name)}</button><div class="post-meta">@${esc(post.handle)} · ${esc(post.date)}</div></div>${post.owner === 'me' ? `<button class="post-delete" data-edit-post="${esc(post.id)}" aria-label="Editar publicación">Editar</button><button class="post-delete" data-delete="${esc(post.id)}" aria-label="Eliminar publicación" title="Eliminar publicación">Eliminar</button>` : ''}</div>
  ${postCarousel(post)}
  <div class="post-content"><h2 class="post-title"><button class="link-button title-link" data-open-post="${esc(post.id)}">${esc(post.title)}</button></h2><p class="post-description">${esc(post.description)}</p><div class="post-actions"><button class="action ${post.liked ? 'liked' : ''}" data-like="${esc(post.id)}">${post.liked ? '♥' : '♡'} &nbsp;${post.likes} me gusta</button><button class="action" data-comments="${esc(post.id)}">◯ &nbsp; Comentar (${Number(post.comment_count || 0)})</button><button class="action right" data-share="${esc(post.id)}">↗ &nbsp; Compartir</button></div></div></article>`;
}

function visibleFeedPosts() {
  if (activeTab === 'profile') return posts.filter(post => post.owner === 'me');
  return posts;
}

function postsHtml(items) {
  if (items.length) return items.map(postCard).join('');
  if (activeTab === 'feed' && searchTerm.trim()) {
    return `<div class="empty-state"><div class="serif">Sin resultados</div><p>No encontramos publicaciones para «${esc(searchTerm.trim())}». Prueba otra ciudad o país.</p><button class="btn btn-outline" type="button" data-clear-search>Limpiar búsqueda</button></div>`;
  }
  if (activeTab === 'public-profile') {
    return `<div class="empty-state"><div class="serif">Sin publicaciones todavía</div><p>${esc(selectedProfile?.name || 'Este viajero')} aún no ha compartido publicaciones.</p></div>`;
  }
  return `<div class="empty-state"><div class="serif">Todavía no hay publicaciones</div><p>Comparte tu primera aventura para empezar tu perfil.</p><button class="btn" data-compose>＋ Compartir una foto</button></div>`;
}

function updatePostList() {
  const list = document.querySelector('#postList');
  if (!list) return;
  const matches = visibleFeedPosts();
  list.innerHTML = postsHtml(matches);
  const status = document.querySelector('#searchStatus');
  if (status) status.textContent = searchTerm.trim() ? `${matches.length} ${matches.length === 1 ? 'publicación encontrada' : 'publicaciones encontradas'}` : '';
  const clear = document.querySelector('#clearSearch');
  if (clear) clear.disabled = !searchTerm;
  const more = document.querySelector('#loadMorePosts');
  if (more) more.hidden = !nextCursor;
}

function profileCard(profile, editable) {
  return `<section class="profile-card" aria-label="Perfil de ${esc(profile.name)}">
    <div class="profile-card-top">${avatar(profile.avatar, profile.name)}<div class="profile-identity"><h2>${esc(profile.name)}</h2><span>@${esc(profile.handle)}</span></div>
      <div class="profile-stats" aria-label="Estadísticas del perfil">
        <div><strong>${Number(profile.post_count || 0)}</strong><span>publicaciones</span></div>
        <button type="button" class="profile-stat-button" data-profile-network="followers" data-handle="${esc(profile.handle)}" aria-label="Ver seguidores de ${esc(profile.name)}"><strong>${Number(profile.followers_count || 0)}</strong><span>seguidores</span></button>
        <button type="button" class="profile-stat-button" data-profile-network="following" data-handle="${esc(profile.handle)}" aria-label="Ver cuentas seguidas por ${esc(profile.name)}"><strong>${Number(profile.following_count || 0)}</strong><span>seguidos</span></button>
      </div>
    </div>
    <p class="profile-bio">${esc(profile.bio || (editable ? 'Añade una descripción para contar quién eres y qué lugares te inspiran.' : 'Este viajero aún no ha añadido una descripción.'))}</p>
    ${editable ? '<button class="btn btn-outline" type="button" data-edit-profile>Editar perfil</button>' : profile.id === user?.id ? '' : `<div class="public-profile-actions"><button class="btn ${profile.is_following ? 'btn-outline' : ''}" type="button" data-profile-follow="${esc(profile.handle)}" data-following="${profile.is_following ? 'true' : 'false'}">${profile.is_following ? 'Siguiendo' : 'Seguir'}</button><button class="btn btn-outline" type="button" data-message-user="${esc(profile.handle)}">Mensaje</button></div>`}
  </section>`;
}

async function openProfileNetwork(handle, kind) {
  const result = await api(`/api/users/${encodeURIComponent(handle)}/${kind}`);
  const title = kind === 'followers' ? 'Seguidores' : 'Seguidos';
  const people = result.users.length
    ? result.users.map(person => `<button type="button" class="network-person" data-open-profile="${esc(person.handle)}">${avatar(person.avatar, person.name)}<span><strong>${esc(person.name)}</strong><small>@${esc(person.handle)}</small></span><span class="network-open">Ver perfil</span></button>`).join('')
    : `<p class="network-empty">${kind === 'followers' ? 'Todavía no tiene seguidores.' : 'Todavía no sigue a otras personas.'}</p>`;
  document.querySelector('#modalBackdrop')?.remove();
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal network-modal" role="dialog" aria-modal="true" aria-labelledby="networkTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Comunidad viajera</span><h2 id="networkTitle">${title}</h2><div class="network-list">${people}</div></section></div>`);
}

function chatThreadListHtml() {
  if (!chatThreads.length) return '<p class="chat-list-empty">Sigue a un viajero para iniciar una conversación privada.</p>';
  return chatThreads.map(thread => `<button type="button" class="chat-thread ${selectedChatHandle === thread.handle ? 'active' : ''}" data-open-chat="${esc(thread.handle)}">${avatar(thread.avatar, thread.name)}<span class="chat-thread-copy"><strong>${esc(thread.name)}</strong><small>${esc(thread.last_message || `@${thread.handle}`)}</small></span>${thread.unread_count ? `<span class="chat-unread">${thread.unread_count > 99 ? '99+' : thread.unread_count}</span>` : ''}</button>`).join('');
}

function chatMessagesHtml() {
  if (!chatMessages.length) return '<div class="chat-empty">Aún no hay mensajes. ¡Saluda a tu viajero!</div>';
  return chatMessages.map(message => `<article class="chat-message ${message.sent_by_me ? 'sent' : 'received'}"><div class="chat-bubble">${message.body ? `<p>${esc(message.body)}</p>` : ''}${message.post_id ? `<button type="button" class="chat-shared-post" data-open-post="${esc(message.post_id)}">${message.post_image ? `<img src="${esc(message.post_image)}" alt="">` : ''}<span><strong>${esc(message.post_title || 'Publicación compartida')}</strong><small>Abrir publicación</small></span></button>` : ''}<small class="chat-message-meta">${esc(message.created_at)}</small></div></article>`).join('');
}

function chatConversationHtml(thread) {
  if (!thread) return '<div class="chat-empty chat-prompt">Elige una conversación para empezar a chatear.</div>';
  return `<header class="chat-header">${avatar(thread.avatar, thread.name)}<div><strong>${esc(thread.name)}</strong><button type="button" class="chat-profile-link" data-open-profile="${esc(thread.handle)}">@${esc(thread.handle)} · Ver perfil</button></div></header><div class="chat-messages" id="chatMessages" aria-live="polite">${chatMessagesHtml()}</div><form id="chatForm" data-handle="${esc(thread.handle)}"><textarea name="body" rows="2" maxlength="1000" placeholder="Escribe un mensaje privado…" required></textarea><button class="btn" type="submit">Enviar</button></form>`;
}

function chatsHtml() {
  const thread = chatThreads.find(item => item.handle === selectedChatHandle);
  return `<div class="app-shell chats-shell"><main class="app-main"><section><div class="feed-title"><div><span class="eyebrow">Conversaciones privadas</span><h1>Chats</h1><p>Tus mensajes y publicaciones que te han compartido.</p></div></div><div class="chat-layout"><aside class="chat-list" id="chatList">${chatThreadListHtml()}</aside><section class="chat-conversation" id="chatConversation">${chatConversationHtml(thread)}</section></div></section></main></div>`;
}

async function refreshCurrentChat() {
  if (activeTab !== 'chats' || !selectedChatHandle) return;
  try {
    const [threads, conversation] = await Promise.all([api('/api/chats'), api(`/api/chats/${encodeURIComponent(selectedChatHandle)}/messages`)]);
    chatThreads = threads.threads;
    chatMessages = conversation.messages;
    const list = document.querySelector('#chatList');
    const content = document.querySelector('#chatMessages');
    if (list) list.innerHTML = chatThreadListHtml();
    if (content) { content.innerHTML = chatMessagesHtml(); content.scrollTop = content.scrollHeight; }
  } catch { /* La conversación se volverá a consultar al navegar o enviar un mensaje. */ }
}

function discoveryResultsHtml() {
  if (discoveryType === 'videos') return `<div class="empty-state"><div class="serif">Todavía no hay videos</div><p>${esc(discoveryResults.message || 'TravelSnap por ahora comparte fotografías.')}</p></div>`;
  if (!discoveryResults.length) return `<div class="empty-state"><div class="serif">No encontramos resultados</div><p>Prueba con otro nombre, lugar o palabra.</p></div>`;
  if (discoveryType === 'users') return `<div class="discovery-users">${discoveryResults.map(person => `<button class="discovery-user" type="button" data-open-profile="${esc(person.handle)}">${avatar(person.avatar, person.name)}<span><strong>${esc(person.name)}</strong><small>@${esc(person.handle)}</small></span><span class="discovery-user-count">${person.followers_count} seguidores</span></button>`).join('')}</div>`;
  if (discoveryType === 'trends') return `<div class="discovery-trends">${discoveryResults.map(place => `<button type="button" class="trend-result" data-trend-city="${esc(place.city)}" data-trend-country="${esc(place.country)}"><span class="trend-rank">↗</span><span><strong>${esc(place.city)}</strong><small>${esc(place.country)}</small></span><span class="trend-count">${place.post_count} ${place.post_count === 1 ? 'foto' : 'fotos'}</span></button>`).join('')}</div>`;
  return `<div class="discovery-photos">${postsHtml(discoveryResults)}</div>`;
}

function discoveryHtml() {
  const categories = [['trends', 'Tendencias'], ['videos', 'Videos'], ['users', 'Usuarios'], ['photos', 'Fotos']];
  return `<div class="app-shell discovery-shell"><main class="app-main"><section><div class="feed-title"><div><span class="eyebrow">Descubre TravelSnap</span><h1>Buscar</h1><p>Encuentra viajeros, destinos y publicaciones.</p></div></div><div class="feed-search discovery-search"><label for="globalSearch">Búsqueda general</label><input id="globalSearch" type="search" autocomplete="off" placeholder="Busca lugares, publicaciones o personas…" maxlength="80" value="${esc(discoveryQuery)}"><div class="discovery-tabs" role="tablist" aria-label="Categorías de búsqueda">${categories.map(([key, label]) => `<button type="button" role="tab" aria-selected="${discoveryType === key}" class="${discoveryType === key ? 'active' : ''}" data-discover-type="${key}">${label}</button>`).join('')}</div><div id="discoveryResults" aria-live="polite">${discoveryResultsHtml()}</div></div></section></main></div>`;
}

function renderApp() {
  const visiblePosts = visibleFeedPosts();
  const isProfile = activeTab === 'profile';
  const isPublicProfile = activeTab === 'public-profile';
  const profile = isPublicProfile ? selectedProfile : user;
  const unreadChatCount = chatThreads.reduce((total, thread) => total + Number(thread.unread_count || 0), 0);
  const searchBox = isProfile || isPublicProfile ? '' : `<div class="feed-search"><label for="feedSearch">Buscar publicaciones</label><div class="search-controls"><input id="feedSearch" type="search" autocomplete="off" placeholder="Ej. Bogotá, Colombia o Italia" maxlength="80" value="${esc(searchTerm)}"><button type="button" id="clearSearch" class="btn btn-outline" data-clear-search ${searchTerm ? '' : 'disabled'}>Limpiar</button></div><p id="searchStatus" role="status" aria-live="polite">${searchTerm.trim() ? `${visiblePosts.length} publicaciones encontradas` : ''}</p></div>`;
  app.innerHTML = `<header class="app-nav"><div class="app-nav-inner"><a class="brand" href="#"><span class="brand-mark">✳</span>travel<span style="font-weight:400">snap</span></a><nav class="app-nav-links"><button data-tab="feed" class="${activeTab === 'feed' ? 'active' : ''}">Inicio</button><button data-tab="discover" class="${activeTab === 'discover' ? 'active' : ''}">Buscar</button><button data-tab="chats" class="${activeTab === 'chats' ? 'active' : ''}">Chats${unreadChatCount ? ` (${unreadChatCount})` : ''}</button><button data-tab="profile" class="${isProfile ? 'active' : ''}">Mi perfil</button>${user.role === 'admin' ? `<button data-tab="admin" class="${activeTab === 'admin' ? 'active' : ''}">Admin</button>` : ''}</nav>${notificationControl()}${themeToggleMarkup()}<div class="app-user">${avatar(user.avatar, user.name)}<div><div class="user-name">${esc(user.name)}</div><div class="quiet">${user.role === 'admin' ? 'Administrador' : 'Viajero/a'}</div></div><button class="btn btn-outline" style="padding:9px 13px;font-size:11px;margin-left:8px" data-logout>Salir</button></div></div></header>
  ${activeTab === 'admin' ? adminHtml() : activeTab === 'discover' ? discoveryHtml() : activeTab === 'chats' ? chatsHtml() : `  <div class="app-shell"><main class="app-main"><section><div class="feed-title"><div><span class="eyebrow">${isProfile || isPublicProfile ? 'Tu espacio viajero' : 'Tu dosis de inspiración'}</span><h1>${isProfile ? 'Mi perfil' : isPublicProfile ? 'Perfil de viajero' : 'Explora el mundo'}</h1><p>${isProfile ? 'Tus publicaciones, comunidad y presentación.' : isPublicProfile ? 'Publicaciones y perfil público.' : 'Historias frescas de viajeros como tú.'}</p></div><button class="btn" data-compose>＋ Publicar</button></div>${isProfile || isPublicProfile ? profileCard(profile, isProfile) : searchBox}<div id="postList">${postsHtml(visiblePosts)}</div><button class="btn btn-outline load-more" id="loadMorePosts" type="button" ${nextCursor ? '' : 'hidden'}>Cargar más historias</button></section>
  <aside class="sidebar"><div class="sidebar-card"><div class="side-label">Tu perfil viajero</div><h3>¡Qué bueno verte, ${esc(user.name.split(' ')[0])}!</h3><div class="sidebar-profile">${avatar(user.avatar, user.name)}<div><div class="user-name">${esc(user.name)}</div><div class="quiet">Una historia en cada destino.</div></div></div><button class="btn btn-outline" style="width:100%;font-size:11px;padding:9px" data-tab="profile">Ver mi perfil</button></div>
  <div class="sidebar-card"><div class="side-label">Comunidad</div><h3>Viajeros para seguir</h3>${suggestions.map(person => `<div class="sidebar-profile">${avatar(person.avatar, person.name)}<div><button class="user-name profile-name-link" type="button" data-open-profile="${esc(person.handle)}">${esc(person.name)}</button><div class="quiet">@${esc(person.handle)}</div></div><button class="btn btn-outline follow" data-follow="${esc(person.handle)}">${person.followed ? 'Siguiendo' : 'Seguir'}</button></div>`).join('')}</div><div class="sidebar-card side-note"><div class="side-label">Una nota de viaje</div><p>“No todos los que vagan están perdidos.”<br><strong>— J. R. R. Tolkien</strong></p></div></aside></main></div>`}`;
}

function openEditProfile() {
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="editProfileTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Mi perfil</span><h2 id="editProfileTitle">Editar perfil</h2><p>Actualiza la información que ven otros viajeros.</p><form id="editProfileForm" novalidate><label class="field"><span>Nombre visible</span><input type="text" name="name" autocomplete="name" required minlength="2" maxlength="80" value="${esc(user.name)}"></label><label class="field"><span>Descripción</span><textarea name="bio" maxlength="500" placeholder="Cuéntales quién eres, qué te gusta viajar y qué lugares te inspiran…">${esc(user.bio || '')}</textarea><small class="field-hint">Hasta 500 caracteres. Se mostrará en tu perfil.</small></label><label class="field"><span>URL de foto de perfil (opcional)</span><input type="url" name="avatar" value="${esc(user.avatar || '')}" placeholder="https://…"></label><label class="field"><span>O elige una imagen (PNG, JPG o WebP, hasta 5 MB)</span><input type="file" name="avatar_file" accept="image/png,image/jpeg,image/webp"></label><div class="form-error" id="profileError" role="alert"></div><button class="btn" type="submit">Guardar cambios</button></form></section></div>`);
  document.querySelector('#editProfileForm [name="name"]').focus();
}

function openEditPost(postId, source = posts) {
  const post = source.find(item => item.id === postId && (item.owner === 'me' || user.role === 'admin'));
  if (!post) return;
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal compose-modal" role="dialog" aria-modal="true" aria-labelledby="editPostTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Tu historia</span><h2 id="editPostTitle">Editar publicación</h2><form id="editPostForm" data-post="${esc(post.id)}"><label class="field"><span>URL HTTPS o ruta de la fotografía</span><input name="image" type="text" required maxlength="2048" value="${esc(post.image)}"></label><label class="field"><span>O reemplaza la foto (PNG, JPG o WebP, hasta 5 MB)</span><input name="image_file" type="file" accept="image/png,image/jpeg,image/webp"></label><label class="field"><span>Título</span><input name="title" required maxlength="90" value="${esc(post.title)}"></label><label class="field"><span>Descripción</span><textarea name="description" required maxlength="300">${esc(post.description)}</textarea></label><div class="post-place-fields"><label class="field"><span>País</span><input name="country" list="countrySuggestions" autocomplete="off" required maxlength="80" value="${esc(post.country)}"><datalist id="countrySuggestions"></datalist></label><label class="field"><span>Ciudad</span><input name="city" list="citySuggestions" autocomplete="off" required maxlength="80" value="${esc(post.city)}"><datalist id="citySuggestions"></datalist><small class="field-hint">Las sugerencias corresponden al país seleccionado. También puedes escribir otra ciudad.</small></label></div><div class="form-error" id="editPostError" role="alert"></div><button class="btn" type="submit">Guardar cambios</button></form></section></div>`);
  setupPlaceSuggestions(document.querySelector('#editPostForm'));
}

async function loadAppData() {
  const params = new URLSearchParams();
  if (activeTab === 'feed' && searchTerm.trim()) params.set('q', searchTerm.trim());
  const postsRequest = activeTab === 'public-profile' && selectedProfile
    ? api(`/api/users/${encodeURIComponent(selectedProfile.handle)}`)
    : activeTab === 'discover'
      ? api(`/api/discover?${new URLSearchParams({ type: discoveryType, q: discoveryQuery })}`)
      : api(`/api/posts${params.size ? `?${params}` : ''}`);
  const [postData, suggestionData, notificationData, userData, chatsData] = await Promise.all([postsRequest, api('/api/suggestions'), api('/api/notifications'), api('/api/me'), activeTab === 'chats' ? api('/api/chats') : Promise.resolve({ threads: [] })]);
  user = userData.user;
  chatThreads = chatsData.threads;
  chatMessages = [];
  if (activeTab === 'chats' && selectedChatHandle) {
    const conversation = await api(`/api/chats/${encodeURIComponent(selectedChatHandle)}/messages`);
    chatMessages = conversation.messages;
    if (!chatThreads.some(thread => thread.handle === conversation.peer.handle)) chatThreads.push({ ...conversation.peer, unread_count: 0 });
  }
  if (activeTab === 'public-profile') {
    selectedProfile = postData.profile;
    posts = postData.posts;
    nextCursor = null;
  } else if (activeTab === 'discover') {
    discoveryResults = postData.results;
    posts = discoveryType === 'photos' ? discoveryResults : [];
    nextCursor = null;
  } else {
    posts = postData.posts;
    nextCursor = postData.next_cursor;
  }
  if (activeTab === 'admin') adminData = await api('/api/admin/overview');
  suggestions = suggestionData.suggestions;
  notifications = notificationData.notifications;
  unreadNotificationCount = notificationData.unread_count;
  clearInterval(notificationTimer);
  notificationTimer = setInterval(refreshNotifications, 15000);
  clearInterval(chatPollTimer);
  renderApp();
  if (activeTab === 'chats' && selectedChatHandle) chatPollTimer = setInterval(refreshCurrentChat, 5000);
}

async function loadMorePosts() {
  if (!nextCursor || loadingMore) return;
  loadingMore = true;
  const button = document.querySelector('#loadMorePosts');
  if (button) { button.disabled = true; button.textContent = 'Cargando…'; }
  try {
    const params = new URLSearchParams({ cursor: nextCursor });
    if (searchTerm.trim()) params.set('q', searchTerm.trim());
    const result = await api(`/api/posts?${params}`);
    posts.push(...result.posts);
    nextCursor = result.next_cursor;
    updatePostList();
  } catch (error) { notify(error.message); }
  finally {
    loadingMore = false;
    if (button) { button.disabled = false; button.textContent = 'Cargar más historias'; }
  }
}

async function searchPosts(query) {
  const requestId = (searchPosts.requestId || 0) + 1;
  searchPosts.requestId = requestId;
  const status = document.querySelector('#searchStatus');
  if (status) status.textContent = query ? 'Buscando en las publicaciones…' : '';
  try {
    const result = await api(`/api/posts${query ? `?q=${encodeURIComponent(query)}` : ''}`);
    if (requestId !== searchPosts.requestId) return;
    posts = result.posts;
    nextCursor = result.next_cursor;
    updatePostList();
  } catch (error) {
    if (requestId === searchPosts.requestId) notify(error.message);
  }
}

async function searchDiscovery(query = discoveryQuery) {
  const requestId = (searchDiscovery.requestId || 0) + 1;
  searchDiscovery.requestId = requestId;
  const target = document.querySelector('#discoveryResults');
  if (target) target.innerHTML = '<div class="empty-state"><div class="serif">Buscando…</div></div>';
  const params = new URLSearchParams({ type: discoveryType, q: query });
  try {
    const result = await api(`/api/discover?${params}`);
    if (requestId !== searchDiscovery.requestId) return;
    discoveryResults = result.results;
    if (discoveryType === 'videos' && result.message) discoveryResults.message = result.message;
    if (discoveryType === 'photos') posts = result.results;
    if (target?.isConnected) target.innerHTML = discoveryResultsHtml();
  } catch (error) {
    if (requestId === searchDiscovery.requestId && target?.isConnected) target.innerHTML = `<div class="empty-state"><p>${esc(error.message)}</p></div>`;
  }
}

async function copyPostLink(postId) {
  const url = new URL(location.href);
  url.searchParams.set('post', postId);
  await navigator.clipboard.writeText(url.href);
  notify('Enlace copiado.');
}

async function openShare(postId) {
  const result = await api('/api/following');
  const people = result.users;
  const choices = people.length ? `<form id="shareForm" data-post="${esc(postId)}"><div class="share-people">${people.map(person => `<label class="share-person"><input type="checkbox" name="recipient" value="${esc(person.id)}"><span>${avatar(person.avatar, person.name)}</span><span><strong>${esc(person.name)}</strong><small>@${esc(person.handle)}</small></span></label>`).join('')}</div><button class="btn" type="submit" disabled>Compartir con seleccionados</button></form>` : '<p class="share-empty">Todavía no sigues a nadie. Puedes copiar el enlace y enviarlo donde quieras.</p>';
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal share-modal" role="dialog" aria-modal="true" aria-labelledby="shareTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Comparte la aventura</span><h2 id="shareTitle">Compartir publicación</h2><button class="btn btn-outline share-copy" type="button" data-copy-post-link="${esc(postId)}">⧉ Copiar enlace</button>${choices}</section></div>`);
}

function openAuth(mode) {
  const register = mode === 'register';
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal" role="dialog" aria-modal="true" aria-labelledby="modalTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">${register ? 'Empieza tu historia' : 'Qué bueno verte de nuevo'}</span><h2 id="modalTitle">${register ? 'Únete a TravelSnap' : 'Bienvenido de vuelta'}</h2><p>${register ? 'Crea tu cuenta y empieza a guardar los lugares que te mueven.' : 'Inicia sesión para volver a explorar tu comunidad viajera.'}</p>
  <form id="authForm" data-mode="${register ? 'register' : 'login'}">${register ? '<label class="field"><span>Tu nombre</span><input name="name" autocomplete="name" placeholder="¿Cómo te llamas?" required minlength="2" maxlength="80"></label>' : ''}<label class="field"><span>Correo electrónico</span><input name="email" type="email" autocomplete="email" placeholder="tu@correo.com" required></label><label class="field"><span>Contraseña</span><input name="password" type="password" autocomplete="${register ? 'new-password' : 'current-password'}" placeholder="${register ? 'Mínimo 8 caracteres' : 'Tu contraseña'}" required minlength="8"></label><div class="form-error" id="authError"></div><button class="btn" type="submit">${register ? 'Crear mi cuenta' : 'Iniciar sesión'} ↗</button></form><div class="modal-switch">${register ? '¿Ya tienes cuenta?' : '¿Primera vez por aquí?'} <button class="text-button" data-switch="${register ? 'login' : 'register'}">${register ? 'Inicia sesión' : 'Crea tu cuenta'}</button></div></section></div>`);
  document.querySelector('[name="email"]').focus();
}

function openCompose() {
  document.body.insertAdjacentHTML('beforeend', `
    <div class="modal-backdrop" id="modalBackdrop">
      <section class="modal compose-modal" role="dialog" aria-modal="true" aria-labelledby="composeTitle">
        <button class="modal-close" data-close aria-label="Cerrar">×</button>
        <span class="eyebrow">Comparte el camino</span>
        <h2 id="composeTitle">Tu próxima historia</h2>
        <p>Cuéntale a la comunidad sobre ese lugar especial.</p>
        <form id="postForm">
          <label class="field"><span>URL de fotografía HTTPS</span>
            <input name="image" type="url" placeholder="https://…" value="https://images.unsplash.com/photo-1476514525535-07fb3b4ae5f1?auto=format&fit=crop&w=1200&q=85">
          </label>
          <label class="field"><span>O sube hasta 5 fotos (PNG, JPG o WebP, máximo 5 MB cada una)</span><input name="image_files" type="file" accept="image/png,image/jpeg,image/webp" multiple></label>
          <div id="postPreview" class="post-preview" hidden>
            <img id="postPreviewImage" alt="Vista previa de la fotografía que se va a publicar">
          </div>
          <p id="postPreviewStatus" class="post-preview-status" role="status" aria-live="polite"></p>
          <label class="field"><span>Título</span>
            <input name="title" placeholder="¿Qué hizo especial este lugar?" required maxlength="90">
          </label>
          <label class="field"><span>Tu historia</span>
            <textarea name="description" placeholder="Comparte un recuerdo o consejo…" required maxlength="300"></textarea>
          </label>
          <div class="post-place-fields">
            <label class="field"><span>País</span><input name="country" list="countrySuggestions" placeholder="Escribe para buscar un país" autocomplete="off" required maxlength="80"><datalist id="countrySuggestions"></datalist></label>
            <label class="field"><span>Ciudad</span><input name="city" list="citySuggestions" placeholder="Primero elige un país" autocomplete="off" required maxlength="80"><datalist id="citySuggestions"></datalist><small class="field-hint">Las sugerencias corresponden al país seleccionado. También puedes escribir otra ciudad.</small></label>
          </div>
          <div class="form-error" id="postError" role="alert"></div>
          <button class="btn" type="submit" id="reviewPostButton" disabled>Revisar publicación ↗</button>
        </form>
        <div id="postReview" class="post-review" hidden></div>
      </section>
    </div>`);
  setupPostPreview();
  setupPlaceSuggestions(document.querySelector('#postForm'));
}

function setupPlaceSuggestions(form) {
  if (!form) return;
  const country = form.elements.country;
  const city = form.elements.city;
  const countryList = form.querySelector('#countrySuggestions');
  const cityList = form.querySelector('#citySuggestions');
  let selectedCountry = normalizePlace(country.value);
  countryList.innerHTML = countryNames.map(name => `<option value="${esc(name)}"></option>`).join('');

  function updateCitySuggestions() {
    const canonical = countryNames.find(name => normalizePlace(name) === normalizePlace(country.value));
    const cities = canonical ? destinationCities[canonical] : [];
    cityList.innerHTML = cities.map(name => `<option value="${esc(name)}"></option>`).join('');
    city.placeholder = cities.length ? 'Escribe o elige una ciudad' : 'Escribe una ciudad';
  }

  updateCitySuggestions();
  country.addEventListener('input', updateCitySuggestions);
  country.addEventListener('change', () => {
    const nextCountry = normalizePlace(country.value);
    if (nextCountry !== selectedCountry) city.value = '';
    selectedCountry = nextCountry;
    updateCitySuggestions();
  });
}

function postPayload(form) {
  const data = new FormData(form);
  return Object.fromEntries(['image', 'title', 'description', 'city', 'country']
    .map(key => [key, String(data.get(key) || '').trim()]));
}

function setupPostPreview() {
  const form = document.querySelector('#postForm');
  const input = form.elements.image;
  const fileInput = form.elements.image_files;
  const preview = document.querySelector('#postPreview');
  const previewImage = document.querySelector('#postPreviewImage');
  const status = document.querySelector('#postPreviewStatus');
  const reviewButton = document.querySelector('#reviewPostButton');
  let requestId = 0;
  let debounceTimer;
  let imageTimer;

  function resetPreview(message, isError = false) {
    form.dataset.verifiedUrl = '';
    reviewButton.disabled = true;
    preview.hidden = true;
    previewImage.removeAttribute('src');
    status.textContent = message;
    status.classList.toggle('preview-error', isError);
  }

  function verifyImage() {
    const url = input.value.trim();
    const currentRequest = ++requestId;
    resetPreview('Comprobando la fotografía…');

    if (!url) {
      resetPreview('Pega una URL HTTPS para ver la fotografía.');
      return;
    }
    let parsed;
    try { parsed = new URL(url); } catch { /* invalid URL */ }
    if (!parsed || parsed.protocol !== 'https:' || !parsed.hostname || url.length > 2048 || parsed.username || parsed.password) {
      resetPreview('Introduce una URL HTTPS válida para la fotografía.', true);
      return;
    }

    const testImage = new Image();
    function fail() {
      if (currentRequest !== requestId) return;
      clearTimeout(imageTimer);
      resetPreview('No se pudo cargar la imagen. Revisa el enlace o usa otra fotografía.', true);
    }
    testImage.onload = () => {
      if (currentRequest !== requestId) return;
      clearTimeout(imageTimer);
      if (!testImage.naturalWidth || !testImage.naturalHeight) return fail();
      previewImage.src = url;
      preview.hidden = false;
      form.dataset.verifiedUrl = url;
      reviewButton.disabled = false;
      status.textContent = 'Fotografía cargada correctamente. Ya puedes revisar tu publicación.';
      status.classList.remove('preview-error');
    };
    testImage.onerror = fail;
    imageTimer = setTimeout(fail, 12000);
    testImage.src = url;
  }

  input.addEventListener('input', () => {
    fileInput.value = '';
    ++requestId; // Invalida respuestas tardías de una URL anterior.
    clearTimeout(debounceTimer);
    clearTimeout(imageTimer);
    resetPreview('Comprobando la fotografía…');
    debounceTimer = setTimeout(verifyImage, 350);
  });
  fileInput.addEventListener('change', () => {
    ++requestId;
    clearTimeout(debounceTimer);
    clearTimeout(imageTimer);
    const files = [...fileInput.files];
    if (!files.length) return verifyImage();
    input.value = '';
    if (files.length > 5 || files.some(file => !['image/jpeg', 'image/png', 'image/webp'].includes(file.type) || file.size > 5 * 1024 * 1024)) {
      resetPreview('Elige hasta 5 imágenes PNG, JPG o WebP de máximo 5 MB cada una.', true);
      fileInput.value = '';
      return;
    }
    previewImage.src = URL.createObjectURL(files[0]);
    preview.hidden = false;
    form.dataset.verifiedUrl = 'upload';
    reviewButton.disabled = false;
    status.textContent = `${files.length} ${files.length === 1 ? 'foto lista' : 'fotos listas'} para subir. Confirma para guardarlas en TravelSnap.`;
    status.classList.remove('preview-error');
  });
  verifyImage();
}

function readFileAsDataUrl(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = () => reject(new Error('No se pudo leer la imagen.'));
    reader.readAsDataURL(file);
  });
}

async function loadComments(postId) {
  const list = document.querySelector('#commentList');
  if (!list) return;
  list.innerHTML = '<div class="empty">Cargando comentarios…</div>';
  try {
    const result = await api(`/api/posts/${encodeURIComponent(postId)}/comments`);
    if (!document.querySelector('#commentList')) return;
    list.innerHTML = result.comments.length ? result.comments.map(comment => `<article class="comment-item">${avatar(comment.avatar, comment.name)}<div><div class="comment-author">${esc(comment.name)} <span>@${esc(comment.handle)}</span></div><p>${esc(comment.body)}</p><small>${esc(comment.created_at)}</small></div></article>`).join('') : '<div class="empty">Todavía no hay comentarios. ¡Sé el primero!</div>';
  } catch (error) {
    if (document.querySelector('#commentList')) list.innerHTML = `<div class="form-error">${esc(error.message)}</div>`;
  }
}

async function openComments(postId) {
  const post = posts.find(item => item.id === postId);
  if (!post) return;
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop"><section class="modal comments-modal" role="dialog" aria-modal="true" aria-labelledby="commentsTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Conversación de viaje</span><h2 id="commentsTitle">Comentarios</h2><p class="comment-post-title">${esc(post.title)} · ${esc(post.city)}, ${esc(post.country)}</p><div class="comment-list" id="commentList"></div><form id="commentForm" data-post="${esc(post.id)}"><input type="hidden" name="request_key" value="${newRequestKey()}"><label class="field"><span>Escribe un comentario</span><textarea name="body" maxlength="1000" placeholder="Comparte una opinión o pregunta…" required></textarea></label><div class="form-error" id="commentError"></div><button class="btn" type="submit">Publicar comentario</button></form></section></div>`);
  await loadComments(postId);
}

async function openPostDetail(postId, pushUrl = true) {
  const data = await api(`/api/posts/${encodeURIComponent(postId)}`);
  const post = data.post;
  if (pushUrl) {
    const url = new URL(location.href);
    url.searchParams.set('post', postId);
    history.pushState({ postId }, '', url);
  }
  const commentForm = user ? `<form id="commentForm" data-post="${esc(post.id)}"><input type="hidden" name="request_key" value="${newRequestKey()}"><label class="field"><span>Escribe un comentario</span><textarea name="body" maxlength="1000" required></textarea></label><div class="form-error" id="commentError"></div><button class="btn" type="submit">Publicar comentario</button></form>` : '<p>Inicia sesión para comentar o dar me gusta.</p>';
  document.body.insertAdjacentHTML('beforeend', `<div class="modal-backdrop" id="modalBackdrop" data-post-detail><section class="modal post-detail-modal" role="dialog" aria-modal="true" aria-labelledby="detailTitle"><button class="modal-close" data-close aria-label="Cerrar">×</button><span class="eyebrow">Historia de viaje</span><h2 id="detailTitle">${esc(post.title)}</h2><button class="post-author link-button" data-open-profile="${esc(post.handle)}">${esc(post.name)} · @${esc(post.handle)}</button>${postCarousel(post, true)}<p class="post-location-text">${esc(post.city)}, ${esc(post.country)}</p><p>${esc(post.description)}</p><div class="post-actions"><button class="action ${post.liked ? 'liked' : ''}" data-like="${esc(post.id)}">${post.liked ? '♥' : '♡'} ${post.likes} me gusta</button><span data-comments-count="${esc(post.id)}">${data.comment_count} comentarios</span></div><h3>Conversación</h3><div class="comment-list" id="commentList"></div>${commentForm}</section></div>`);
  await loadComments(post.id);
}

function setSlide(index) {
  slide = index;
  const image = document.querySelector('#heroImage');
  if (!image) return;
  image.classList.add('fade');
  setTimeout(() => {
    const photo = photos[index];
    image.src = photo.image;
    document.querySelector('#heroCountry').textContent = photo.country;
    document.querySelector('#heroPlace').textContent = photo.place;
    image.classList.remove('fade');
    document.querySelectorAll('.carousel-dot').forEach((dot, i) => dot.classList.toggle('active', i === index));
  }, 220);
}

document.addEventListener('click', async event => {
  const carouselStep = event.target.closest('[data-carousel-step]');
  if (carouselStep) {
    const carousel = carouselStep.closest('[data-post-carousel]');
    const images = JSON.parse(carousel.dataset.images || '[]');
    if (images.length > 1) {
      const index = (Number(carousel.dataset.index || 0) + Number(carouselStep.dataset.carouselStep) + images.length) % images.length;
      carousel.dataset.index = index;
      const image = carousel.querySelector('[data-carousel-image]');
      image.src = images[index];
      carousel.querySelector('[data-carousel-count]').textContent = `${index + 1} / ${images.length}`;
    }
    return;
  }
  const themeButton = event.target.closest('[data-theme-toggle]');
  if (themeButton) {
    setTheme(document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark');
    return;
  }
  const auth = event.target.closest('[data-auth]');
  if (auth) return openAuth(auth.dataset.auth);
  if (event.target.closest('[data-close]') || event.target.id === 'modalBackdrop') {
    const backdrop = document.querySelector('#modalBackdrop');
    if (backdrop?.hasAttribute('data-post-detail')) {
      const url = new URL(location.href); url.searchParams.delete('post'); history.replaceState({}, '', url);
    }
    return backdrop?.remove();
  }
  const switchButton = event.target.closest('[data-switch]');
  if (switchButton) { const mode = switchButton.dataset.switch; document.querySelector('#modalBackdrop').remove(); return openAuth(mode); }
  if (event.target.closest('[data-notifications]')) {
    notificationsOpen = !notificationsOpen;
    if (notificationsOpen) await refreshNotifications();
    renderApp();
    return;
  }
  if (event.target.closest('[data-mark-all-read]')) {
    try { await api('/api/notifications/read-all', { method: 'PATCH' }); await refreshNotifications(); renderApp(); }
    catch (error) { notify(error.message); }
    return;
  }
  const notificationButton = event.target.closest('[data-notification-id]');
  if (notificationButton) {
    const item = notifications.find(notification => notification.id === notificationButton.dataset.notificationId);
    if (!item) return;
    try {
      if (!item.read_at) await api(`/api/notifications/${encodeURIComponent(item.id)}`, { method: 'PATCH', body: { read: true } });
      notificationsOpen = false;
      if (item.post_id) {
        if (item.type === 'share') { await openPostDetail(item.post_id); return; }
        activeTab = 'feed';
        searchTerm = '';
        await loadAppData();
        const card = document.querySelector(`[data-post-id="${CSS.escape(item.post_id)}"]`);
        card?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        if (item.type === 'comment') openComments(item.post_id);
      } else {
        await loadAppData();
        notify(`${item.actor_name} empezó a seguirte.`);
      }
    } catch (error) { notify(error.message); }
    return;
  }
  const discoverTab = event.target.closest('[data-discover-type]');
  if (discoverTab) {
    discoveryType = discoverTab.dataset.discoverType;
    document.querySelectorAll('[data-discover-type]').forEach(button => {
      const active = button === discoverTab;
      button.classList.toggle('active', active);
      button.setAttribute('aria-selected', String(active));
    });
    await searchDiscovery();
    return;
  }
  const trend = event.target.closest('[data-trend-city]');
  if (trend) {
    discoveryQuery = trend.dataset.trendCity;
    discoveryType = 'photos';
    renderApp();
    const search = document.querySelector('#globalSearch');
    if (search) search.value = discoveryQuery;
    await searchDiscovery();
    return;
  }
  const copyLinkButton = event.target.closest('[data-copy-post-link]');
  if (copyLinkButton) {
    try { await copyPostLink(copyLinkButton.dataset.copyPostLink); }
    catch { notify('No se pudo copiar; revisa los permisos del navegador.'); }
    return;
  }
  const dot = event.target.closest('[data-slide]');
  if (dot) return setSlide(Number(dot.dataset.slide));
  const postDetailButton = event.target.closest('[data-open-post]');
  if (postDetailButton) {
    try { await openPostDetail(postDetailButton.dataset.openPost); }
    catch (error) { notify(error.message); }
    return;
  }
  const tab = event.target.closest('[data-tab]');
  if (tab) { selectedProfile = null; activeTab = tab.dataset.tab; try { await loadAppData(); } catch (error) { notify(error.message); } return; }
  const chatButton = event.target.closest('[data-open-chat]');
  if (chatButton) {
    selectedChatHandle = chatButton.dataset.openChat;
    activeTab = 'chats';
    try { await loadAppData(); } catch (error) { notify(error.message); }
    return;
  }
  if (event.target.closest('[data-logout]')) {
    try { await api('/api/logout', { method: 'POST', body: {} }); user = null; activeTab = 'feed'; adminData = null; posts = []; suggestions = []; notifications = []; chatThreads = []; chatMessages = []; selectedChatHandle = null; unreadNotificationCount = 0; clearInterval(notificationTimer); clearInterval(chatPollTimer); renderLanding(); notify('Sesión cerrada. ¡Hasta el próximo viaje!'); }
    catch (error) { notify(error.message); }
    return;
  }
  if (event.target.closest('[data-compose]')) return openCompose();
  if (event.target.closest('[data-edit-profile]')) return openEditProfile();
  if (event.target.closest('#loadMorePosts')) return loadMorePosts();
  const networkButton = event.target.closest('[data-profile-network]');
  if (networkButton) {
    try { await openProfileNetwork(networkButton.dataset.handle, networkButton.dataset.profileNetwork); }
    catch (error) { notify(error.message); }
    return;
  }
  const openProfile = event.target.closest('[data-open-profile]');
  if (openProfile) {
    try { document.querySelector('#modalBackdrop')?.remove(); const url = new URL(location.href); url.searchParams.delete('post'); history.replaceState({}, '', url); selectedProfile = { handle: openProfile.dataset.openProfile }; activeTab = 'public-profile'; await loadAppData(); }
    catch (error) { notify(error.message); }
    return;
  }
  const editPostButton = event.target.closest('[data-edit-post]');
  if (editPostButton) return openEditPost(editPostButton.dataset.editPost);
  if (event.target.closest('[data-clear-search]')) {
    searchTerm = '';
    const search = document.querySelector('#feedSearch');
    if (search) { search.value = ''; search.focus(); }
    clearTimeout(searchTimer);
    await searchPosts('');
    return;
  }
  const backToPost = event.target.closest('[data-post-back]');
  if (backToPost) {
    document.querySelector('#postReview').hidden = true;
    document.querySelector('#postForm').hidden = false;
    return;
  }
  const confirmPost = event.target.closest('[data-post-confirm]');
  if (confirmPost) {
    const form = document.querySelector('#postForm');
    const payload = postPayload(form);
    const imageFiles = [...form.elements.image_files.files];
    const reviewError = document.querySelector('#postReviewError');
    if (imageFiles.length ? form.dataset.verifiedUrl !== 'upload' : form.dataset.verifiedUrl !== payload.image) {
      reviewError.textContent = 'La imagen cambió. Vuelve al formulario y comprueba la vista previa.';
      return;
    }
    confirmPost.disabled = true;
    try {
      const submittedPayload = { ...payload };
      if (imageFiles.length) {
        submittedPayload.images_data = await Promise.all(imageFiles.map(readFileAsDataUrl));
        submittedPayload.image = '';
      }
      await api('/api/posts', { method: 'POST', body: submittedPayload });
      document.querySelector('#modalBackdrop')?.remove();
      activeTab = 'feed';
      await loadAppData();
      notify('Tu historia ya forma parte del feed.');
    } catch (error) {
      reviewError.textContent = error.message;
      confirmPost.disabled = false;
    }
    return;
  }

  const deleteButton = event.target.closest('[data-delete]');
  if (deleteButton) {
    const post = posts.find(item => item.id === deleteButton.dataset.delete);
    if (post?.owner === 'me' && window.confirm('¿Quieres eliminar esta publicación? Esta acción no se puede deshacer.')) {
      try { await api(`/api/posts/${encodeURIComponent(post.id)}`, { method: 'DELETE' }); await loadAppData(); notify('Publicación eliminada.'); }
      catch (error) { notify(error.message); }
    }
    return;
  }
  const likeButton = event.target.closest('[data-like]');
  if (likeButton) {
    let post = posts.find(item => item.id === likeButton.dataset.like);
    if (!post && document.querySelector('[data-post-detail]')) {
      try { post = (await api(`/api/posts/${encodeURIComponent(likeButton.dataset.like)}`)).post; }
      catch (error) { notify(error.message); return; }
    }
    if (!post) return;
    try {
      const result = await api(`/api/posts/${encodeURIComponent(post.id)}/likes`, { method: post.liked ? 'DELETE' : 'POST', ...(post.liked ? {} : { body: {} }) });
      post.liked = result.liked;
      post.likes = result.likes;
      const feedCopy = posts.find(item => item.id === post.id);
      if (feedCopy) { feedCopy.liked = post.liked; feedCopy.likes = post.likes; }
      likeButton.classList.toggle('liked', post.liked);
      likeButton.textContent = `${post.liked ? '♥' : '♡'} ${post.likes} me gusta`;
    }
    catch (error) { notify(error.message); }
    return;
  }
  const followButton = event.target.closest('[data-follow]');
  if (followButton) {
    const handle = followButton.dataset.follow;
    const person = suggestions.find(item => item.handle === handle);
    try { await api(`/api/follows/${encodeURIComponent(handle)}`, { method: person?.followed ? 'DELETE' : 'POST', ...(person?.followed ? {} : { body: {} }) }); await loadAppData(); }
    catch (error) { notify(error.message); }
    return;
  }
  const profileFollowButton = event.target.closest('[data-profile-follow]');
  if (profileFollowButton) {
    const handle = profileFollowButton.dataset.profileFollow;
    const isFollowing = profileFollowButton.dataset.following === 'true';
    if (isFollowing && !window.confirm(`¿Dejar de seguir a @${handle}?`)) return;
    try {
      await api(`/api/follows/${encodeURIComponent(handle)}`, { method: isFollowing ? 'DELETE' : 'POST', ...(isFollowing ? {} : { body: {} }) });
      await loadAppData();
    } catch (error) { notify(error.message); }
    return;
  }
  const messageUserButton = event.target.closest('[data-message-user]');
  if (messageUserButton) {
    selectedChatHandle = messageUserButton.dataset.messageUser;
    activeTab = 'chats';
    try { await loadAppData(); } catch (error) { notify(error.message); }
    return;
  }
  const commentsButton = event.target.closest('[data-comments]');
  if (commentsButton) return openComments(commentsButton.dataset.comments);
  if (event.target.closest('[data-share]')) {
    try { await openShare(event.target.closest('[data-share]').dataset.share); }
    catch (error) { notify(error.message); }
  }
});

document.addEventListener('touchstart', event => {
  const carousel = event.target.closest('[data-post-carousel]');
  if (carousel && event.touches.length === 1) carousel.dataset.touchStartX = event.touches[0].clientX;
}, { passive: true });

document.addEventListener('touchend', event => {
  const carousel = event.target.closest('[data-post-carousel]');
  if (!carousel || !carousel.dataset.touchStartX || !event.changedTouches.length) return;
  const delta = event.changedTouches[0].clientX - Number(carousel.dataset.touchStartX);
  delete carousel.dataset.touchStartX;
  const images = JSON.parse(carousel.dataset.images || '[]');
  if (images.length < 2 || Math.abs(delta) < 40) return;
  const index = (Number(carousel.dataset.index || 0) + (delta < 0 ? 1 : -1) + images.length) % images.length;
  carousel.dataset.index = index;
  carousel.querySelector('[data-carousel-image]').src = images[index];
  carousel.querySelector('[data-carousel-count]').textContent = `${index + 1} / ${images.length}`;
}, { passive: true });

document.addEventListener('input', event => {
  if (event.target.id === 'feedSearch') {
    searchTerm = event.target.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => searchPosts(searchTerm.trim()), 250);
  }
  if (event.target.id === 'globalSearch') {
    discoveryQuery = event.target.value;
    clearTimeout(searchTimer);
    searchTimer = setTimeout(() => searchDiscovery(discoveryQuery.trim()), 250);
  }
});

document.addEventListener('change', event => {
  if (event.target.matches('#shareForm input[name="recipient"]')) {
    const submit = document.querySelector('#shareForm button[type="submit"]');
    if (submit) submit.disabled = !document.querySelector('#shareForm input[name="recipient"]:checked');
  }
});

document.addEventListener('submit', async event => {
  if (event.target.id === 'chatForm') {
    event.preventDefault();
    const form = event.target;
    const textarea = form.elements.body;
    const body = textarea.value.trim();
    if (!body) return;
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      await api(`/api/chats/${encodeURIComponent(form.dataset.handle)}/messages`, { method: 'POST', body: { body } });
      await loadAppData();
      document.querySelector('#chatMessages')?.scrollTo({ top: document.querySelector('#chatMessages').scrollHeight, behavior: 'smooth' });
    } catch (error) { notify(error.message); button.disabled = false; }
    return;
  }
  if (event.target.id === 'shareForm') {
    event.preventDefault();
    const form = event.target;
    const recipients = [...form.querySelectorAll('input[name="recipient"]:checked')].map(input => input.value);
    if (!recipients.length) return;
    const button = form.querySelector('button[type="submit"]');
    button.disabled = true;
    try {
      const result = await api(`/api/posts/${encodeURIComponent(form.dataset.post)}/shares`, { method: 'POST', body: { recipient_ids: recipients } });
      document.querySelector('#modalBackdrop')?.remove();
      await refreshNotifications();
      notify(`Publicación compartida con ${result.shared_count} ${result.shared_count === 1 ? 'viajero' : 'viajeros'}. La encontrarás en Chats.`);
    } catch (error) { notify(error.message); button.disabled = false; }
    return;
  }
  if (event.target.id === 'editPostForm') {
    event.preventDefault();
    const form = event.target;
    const data = new FormData(form);
    const payload = Object.fromEntries(['image', 'title', 'description', 'city', 'country'].map(key => [key, String(data.get(key) || '').trim()]));
    const errorTarget = document.querySelector('#editPostError');
    let imageUrl;
    const imageFile = form.elements.image_file.files[0];
    try { imageUrl = new URL(payload.image); } catch { /* puede ser una ruta local */ }
    const isSafeLocalImage = /^\/media\/[a-f0-9]{40}\.(jpg|png|webp)$/.test(payload.image);
    if (imageFile ? (!['image/jpeg', 'image/png', 'image/webp'].includes(imageFile.type) || imageFile.size > 5 * 1024 * 1024) : ((!imageUrl || imageUrl.protocol !== 'https:' || !imageUrl.hostname) && !isSafeLocalImage)) {
      errorTarget.textContent = 'Usa una URL HTTPS o una foto PNG, JPG o WebP de hasta 5 MB.';
      return;
    }
    const button = form.querySelector('button[type=submit]');
    button.disabled = true;
    try {
      if (imageFile) { payload.image_data = await readFileAsDataUrl(imageFile); payload.image = ''; }
      await api(`/api/posts/${encodeURIComponent(form.dataset.post)}`, { method: 'PATCH', body: payload });
      document.querySelector('#modalBackdrop')?.remove();
      await loadAppData();
      notify('Publicación actualizada.');
    } catch (error) {
      errorTarget.textContent = error.message;
      button.disabled = false;
    }
    return;
  }
  if (event.target.id === 'editProfileForm') {
    event.preventDefault();
    const form = event.target;
    const formData = new FormData(form);
    const name = String(formData.get('name') || '').trim();
    const errorTarget = form.querySelector('#profileError');
    if (name.length < 2 || name.length > 80) {
      errorTarget.textContent = 'El nombre debe tener entre 2 y 80 caracteres.';
      return;
    }
    const button = form.querySelector('button[type=submit]');
    button.disabled = true;
    try {
      const payload = { name, bio: String(formData.get('bio') || '').trim(), avatar: String(formData.get('avatar') || '').trim() };
      const avatarFile = form.elements.avatar_file.files[0];
      if (avatarFile) {
        if (!['image/jpeg', 'image/png', 'image/webp'].includes(avatarFile.type) || avatarFile.size > 5 * 1024 * 1024) {
          throw new Error('La foto debe ser PNG, JPG o WebP y pesar hasta 5 MB.');
        }
        payload.avatar_data = await readFileAsDataUrl(avatarFile);
      }
      const result = await api('/api/me', { method: 'PATCH', body: payload });
      user = result.user;
      document.querySelector('#modalBackdrop')?.remove();
      await loadAppData();
      notify('Tu nombre se actualizó correctamente.');
    } catch (error) {
      errorTarget.textContent = error.message;
      button.disabled = false;
    }
    return;
  }
  if (event.target.id === 'authForm') {
    event.preventDefault();
    const form = event.target;
    const data = new FormData(form);
    const payload = { email: String(data.get('email')).trim(), password: String(data.get('password')) };
    const register = form.dataset.mode === 'register';
    if (register) payload.name = String(data.get('name')).trim();
    try {
      const result = await api(register ? '/api/register' : '/api/login', { method: 'POST', body: payload });
      user = result.user;
      activeTab = user.role === 'admin' ? 'admin' : 'feed';
      document.querySelector('#modalBackdrop').remove();
      await loadAppData();
      notify(register ? '¡Tu cuenta quedó guardada en TravelSnap!' : '¡Qué bueno tenerte de vuelta!');
    } catch (error) {
      const target = document.querySelector('#authError');
      if (target) target.textContent = error.message;
    }
  }

  if (event.target.id === 'postForm') {
    event.preventDefault();
    const form = event.target;
    const payload = postPayload(form);
    const errorTarget = document.querySelector('#postError');
    errorTarget.textContent = '';
    const selectedFiles = [...form.elements.image_files.files];
    if (selectedFiles.length ? form.dataset.verifiedUrl !== 'upload' : (!payload.image || form.dataset.verifiedUrl !== payload.image)) {
      errorTarget.textContent = 'Primero debes cargar correctamente la vista previa de la imagen.';
      return;
    }
    if (!payload.title || !payload.description || !payload.city || !payload.country) {
      errorTarget.textContent = 'Completa el título, la descripción, la ciudad y el país.';
      return;
    }

    const review = document.querySelector('#postReview');
    review.innerHTML = `<h3>Confirma tu publicación</h3>
      <img class="post-review-image" src="${esc(document.querySelector('#postPreviewImage').src)}" alt="Fotografía de la publicación">
      <h4>${esc(payload.title)}</h4>
      <p>${esc(payload.description)}</p>
      <p class="post-review-location">⌖ ${esc(payload.city)}, ${esc(payload.country)}</p>
      <div class="post-review-actions">
        <button type="button" class="btn btn-outline" data-post-back>Volver a editar</button>
        <button type="button" class="btn" data-post-confirm>Confirmar y publicar ↗</button>
      </div>
      <div class="form-error" id="postReviewError" role="alert"></div>`;
    form.hidden = true;
    review.hidden = false;
  }

  if (event.target.id === 'commentForm') {
    event.preventDefault();
    const form = event.target;
    const postId = form.dataset.post;
    const body = String(new FormData(form).get('body') || '').trim();
    const requestKey = String(new FormData(form).get('request_key') || '');
    const submitButton = form.querySelector('button[type="submit"]');
    submitButton.disabled = true;
    try {
      await api(`/api/posts/${encodeURIComponent(postId)}/comments`, { method: 'POST', body: { body, request_key: requestKey } });
      const cardButton = document.querySelector(`[data-comments="${CSS.escape(postId)}"]`);
      const detailCount = document.querySelector(`[data-comments-count="${CSS.escape(postId)}"]`)?.textContent.match(/\d+/)?.[0];
      const visibleCount = Number(cardButton?.textContent.match(/\d+/)?.[0] || detailCount || posts.find(post => post.id === postId)?.comment_count || 0);
      const updatedCount = visibleCount + 1;
      for (const post of posts.filter(item => item.id === postId)) post.comment_count = updatedCount;
      document.querySelectorAll(`[data-comments="${CSS.escape(postId)}"]`).forEach(button => { button.textContent = `◯  Comentar (${updatedCount})`; });
      document.querySelectorAll(`[data-comments-count="${CSS.escape(postId)}"]`).forEach(label => { label.textContent = `${updatedCount} comentarios`; });
      form.reset();
      form.querySelector('[name="request_key"]').value = newRequestKey();
      await loadComments(postId);
      await refreshNotifications();
      notify('Comentario publicado.');
    } catch (error) {
      const target = document.querySelector('#commentError');
      if (target) target.textContent = error.message;
    } finally {
      if (submitButton.isConnected) submitButton.disabled = false;
    }
  }
});

document.addEventListener('keydown', event => {
  if (event.key === 'Escape') {
    const detail = document.querySelector('#modalBackdrop[data-post-detail]');
    if (detail) { const url = new URL(location.href); url.searchParams.delete('post'); history.replaceState({}, '', url); }
    document.querySelector('#modalBackdrop')?.remove();
  }
});

window.addEventListener('popstate', async () => {
  document.querySelector('#modalBackdrop[data-post-detail]')?.remove();
  const postId = new URLSearchParams(location.search).get('post');
  if (postId) {
    try { await openPostDetail(postId, false); }
    catch (error) { notify(error.message); }
  }
});

async function initialize() {
  const loadingStartedAt = performance.now();
  renderLanding();
  setInterval(() => setSlide((slide + 1) % photos.length), 5200);
  const deepLinkPost = new URLSearchParams(location.search).get('post');
  try {
    const result = await api('/api/me');
    user = result.user;
    if (user.role === 'admin') activeTab = 'admin';
    await loadAppData();
  } catch (error) {
    if (error.status !== 401) notify('No se pudo conectar con TravelSnap. Comprueba que el servidor esté activo.');
  } finally {
    const loader = document.querySelector('#loadingScreen');
    if (loader) {
      const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
      const minimumDisplayMs = reducedMotion ? 900 : 2600;
      const remainingMs = Math.max(0, minimumDisplayMs - (performance.now() - loadingStartedAt));
      if (remainingMs) await new Promise(resolve => setTimeout(resolve, remainingMs));
      loader.classList.add('is-hiding');
      setTimeout(() => loader.remove(), 500);
    }
  }
  if (deepLinkPost) {
    try { await openPostDetail(deepLinkPost, false); }
    catch (error) { notify(error.message); }
  }
}

initialize();
