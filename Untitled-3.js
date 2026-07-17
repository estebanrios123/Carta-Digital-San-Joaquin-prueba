const app = document.getElementById("app");
const LOGO_URL = "https://www.sanjoaquin.com.co/wp-content/uploads/2025/11/LOGO-SJ-HOME-05.png";

let state = {
  view: "menu",
  categories: [],
  dishes: [],
  selectedCategory: null,
  modalDish: null
};

function fmt(price) {
  return "$" + Number(price || 0).toLocaleString("es-CO");
}

async function loadMenuData() {
  try {
    const response = await fetch("/api/menu");
    if (!response.ok) throw new Error("No se pudo cargar el menú");
    const data = await response.json();
    state.categories = data.categories || [];
    state.dishes = data.dishes || [];
    if (!state.selectedCategory && state.categories.length) {
      state.selectedCategory = state.categories[0].key;
    }
    render();
  } catch (error) {
    console.error(error);
    app.innerHTML = `<div class="hub"><div class="welcome-frame" style="margin:40px auto;max-width:640px">
      <div class="eyebrow">Conectando base de datos</div>
      <h2 style="margin:10px 0">No se pudo cargar el menú</h2>
      <p>Revisa que el servidor esté corriendo en http://localhost:8000</p>
    </div></div>`;
  }
}

function go(view, categoryKey = null) {
  state.view = view;
  state.selectedCategory = categoryKey || state.selectedCategory;
  render();
}

function openModal(dishId) {
  state.modalDish = dishId;
  render();
}

function closeModal() {
  state.modalDish = null;
  render();
}

function topbar(active) {
  return `
  <div class="topbar">
    <div class="brand-logo" onclick="go('menu')" style="cursor:pointer" role="button" aria-label="Inicio">
      <img src="${LOGO_URL}" alt="San Joaquín">
    </div>
    <nav>
      <button class="icon-btn ${active === "menu" ? "active" : ""}" onclick="go('menu')">☰ Carta</button>
      <button class="icon-btn ${active === "admin" ? "active" : ""}" onclick="go('admin')">⚙ Admin</button>
    </nav>
  </div>`;
}

function footer() {
  return `
    <div class="site-footer">
      <div class="brand-foot">SAN JOAQUÍN</div>
      <div class="sub-foot">Hotel Campestre · Restaurante</div>
      <div class="tag-foot">Menú conectado a base de datos local</div>
    </div>`;
}

function viewMenu() {
  return `
    ${topbar("menu")}
    <div class="hub">
      <div class="hub-head">
        <div class="eyebrow">Nuestra Carta</div>
        <h2>Elija su experiencia</h2>
        <p>Ahora los platos se cargan desde una base de datos local y quedan listos para crecer con tu negocio.</p>
      </div>
      <div class="cat-grid">
        ${state.categories.map((c) => `
          <button class="cat-tile accent-${c.accent || "maroon"}" onclick="go('category','${c.key}')">
            <div class="cat-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M6 3h12l-1.5 8.5a4.5 4.5 0 0 1-9 0z"/><path d="M12 15v6"/><path d="M8 21h8"/></svg></div>
            <h3>${c.label}</h3>
            <span>${c.tag || "Platos preparados para tu mesa"}</span>
            <div class="cat-count">${state.dishes.filter((d) => d.cat === c.key).length} platos</div>
          </button>
        `).join("")}
      </div>
    </div>
    ${footer()}
  `;
}

function viewCategory() {
  const category = state.categories.find((c) => c.key === state.selectedCategory) || state.categories[0];
  const dishes = state.dishes.filter((d) => d.cat === category?.key);

  return `
    ${topbar("menu")}
    <div class="cat-header">
      <div>
        <div class="eyebrow">${category?.tag || "Menú"}</div>
        <h2>${category?.label || "Categoría"}</h2>
      </div>
      <button class="btn ghost small" onclick="go('menu')">← Volver</button>
    </div>
    <div class="dish-list">
      ${dishes.map((dish) => dishCard(dish)).join("")}
    </div>
    ${footer()}
    ${state.modalDish ? modalCard(state.modalDish) : ""}
  `;
}

function dishCard(dish) {
  return `
    <div class="dish-card">
      <div class="dish-thumb" onclick="openModal('${dish.id}')">
        <div class="dish-badges">
          <span class="badge chef">3D</span>
        </div>
        <div style="display:flex;align-items:center;justify-content:center;height:100%;background:linear-gradient(135deg,#f7f2e8,#efe4ca)">
          <div style="text-align:center;padding:18px;color:#8b1e3f;font-weight:700">${dish.name}</div>
        </div>
      </div>
      <div class="dish-body">
        <div class="row-top">
          <h3>${dish.name}</h3>
          <div class="dish-price">${fmt(dish.precio)}</div>
        </div>
        <p class="dish-ing">${dish.ingredientes || "Deliciosa preparación de la casa"}</p>
      </div>
    </div>`;
}

function modalCard(dishId) {
  const dish = state.dishes.find((item) => item.id === dishId);
  if (!dish) return "";
  return `
  <div class="modal-overlay" onclick="closeModal()">
    <div class="modal-box" onclick="event.stopPropagation()">
      <div class="modal-viewer-wrap" style="display:flex;align-items:center;justify-content:center;background:#f7f2e8;padding:24px">
        <div style="text-align:center">
          <div class="eyebrow">Vista previa</div>
          <h3>${dish.name}</h3>
          <p class="dish-ing">${dish.ingredientes || "Preparación de la casa"}</p>
          <div class="dish-qty">${fmt(dish.precio)}</div>
        </div>
      </div>
      <div class="modal-info">
        <button class="btn ghost small" onclick="closeModal()">Cerrar</button>
      </div>
    </div>
  </div>`;
}

function render() {
  if (!app) return;
  if (state.view === "category") {
    app.innerHTML = viewCategory();
  } else {
    app.innerHTML = viewMenu();
  }
}

loadMenuData();
