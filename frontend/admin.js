// Panel de administrador. Usa las utilidades globales de app.js (api, esc, notify...).
let adminData = null;
let adminSection = 'summary';
const adminSections = { summary: 'Resumen', posts: 'Publicaciones', comments: 'Comentarios', users: 'Usuarios' };

function adminTable(headers, rows) {
  if (!rows.length) return '<p class="admin-empty">No hay registros.</p>';
  return `<div class="admin-table-wrap"><table class="admin-table"><thead><tr>${headers.map(h => `<th>${h}</th>`).join('')}</tr></thead><tbody>${rows.join('')}</tbody></table></div>`;
}

function adminDelete(kind, id) {
  return `<button type="button" class="post-delete" data-admin-delete="${kind}" data-id="${esc(id)}">Eliminar</button>`;
}

function adminPostsTable(items) {
  return adminTable(['Publicación', 'Autor', 'Lugar', 'Me gusta', 'Acciones'], items.map(p => `<tr><td><div class="admin-post"><img src="${esc(p.image)}" alt=""><strong>${esc(p.title)}</strong></div></td><td>${esc(p.name)}<small>@${esc(p.handle)}</small></td><td>${esc(p.city)}, ${esc(p.country)}</td><td>${p.likes}</td><td><div class="admin-actions"><button type="button" class="post-delete" data-admin-edit="${esc(p.id)}">Editar</button>${adminDelete('posts', p.id)}</div></td></tr>`));
}

function adminContent() {
  const { posts: items, comments, users } = adminData;
  if (adminSection === 'posts') return adminPostsTable(items);
  if (adminSection === 'comments') return adminTable(['Comentario', 'Autor', 'Publicación', 'Acciones'], comments.map(c => `<tr><td>${esc(c.body)}</td><td>${esc(c.name)}<small>@${esc(c.handle)}</small></td><td>${esc(c.post_title)}</td><td>${adminDelete('comments', c.id)}</td></tr>`));
  if (adminSection === 'users') return adminTable(['Usuario', 'Correo', 'Publicaciones', 'Acciones'], users.map(u => `<tr><td>${esc(u.name)}<small>@${esc(u.handle)}</small></td><td>${esc(u.email)}</td><td>${u.posts}</td><td>${u.role === 'admin' ? 'Administrador' : adminDelete('users', u.id)}</td></tr>`));
  const kpis = [['Usuarios', users.length], ['Publicaciones', items.length], ['Comentarios', comments.length], ['Me gusta', items.reduce((sum, p) => sum + p.likes, 0)]];
  return `<div class="admin-kpis">${kpis.map(([label, value]) => `<div><span>${label}</span><strong>${value}</strong></div>`).join('')}</div><h2 class="serif">Publicaciones recientes</h2>${adminPostsTable(items.slice(0, 5))}`;
}

function adminHtml() {
  if (!adminData) return '';
  return `<div class="admin-layout"><nav class="admin-menu" aria-label="Secciones de administración">${Object.entries(adminSections).map(([key, label]) => `<button type="button" data-admin-section="${key}" class="${key === adminSection ? 'active' : ''}">${label}</button>`).join('')}</nav><main class="admin-content"><h1 class="serif">${adminSections[adminSection]}</h1>${adminContent()}</main></div>`;
}

document.addEventListener('click', async event => {
  const section = event.target.closest('[data-admin-section]');
  if (section) { adminSection = section.dataset.adminSection; renderApp(); return; }
  const edit = event.target.closest('[data-admin-edit]');
  if (edit) return openEditPost(edit.dataset.adminEdit, adminData.posts);
  const remove = event.target.closest('[data-admin-delete]');
  if (!remove) return;
  const { adminDelete: kind, id } = remove.dataset;
  const warning = {
    posts: '¿Eliminar esta publicación?',
    comments: '¿Eliminar este comentario?',
    users: '¿Eliminar este usuario? También se borrarán sus publicaciones y comentarios.'
  }[kind];
  if (!window.confirm(`${warning} Esta acción no se puede deshacer.`)) return;
  try {
    await api(`${kind === 'posts' ? '/api/posts' : `/api/admin/${kind}`}/${encodeURIComponent(id)}`, { method: 'DELETE' });
    await loadAppData();
    notify('Eliminado correctamente.');
  } catch (error) { notify(error.message); }
});
