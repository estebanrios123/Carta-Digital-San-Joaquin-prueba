from pathlib import Path
root = Path(r"c:\Users\grios\OneDrive\Documents\prueba san joaquin")

js = r'''const app = document.getElementById("app");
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
'''

server = r'''import json
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
DB_PATH = ROOT / "san_joaquin.db"

INITIAL_CATEGORIES = [
    {"key": "entradas", "label": "Entradas", "tag": "Aperitivos para compartir", "accent": "maroon"},
    {"key": "criollo", "label": "Criollo Colombiano", "tag": "Tradición en cada plato", "accent": "maroon"},
    {"key": "saludable", "label": "Saludable", "tag": "Opciones ligeras", "accent": "green"},
    {"key": "bebidas", "label": "Bebidas", "tag": "Refrescantes y clásicas", "accent": "green"},
]

INITIAL_DISHES = [
    {"id": "e1", "cat": "entradas", "name": "Ceviche de Chinchulines", "ingredientes": "Chinchulines crocantes, salsa cítrica", "precio": 20000, "model": "../modelos 3D/ceviche-de-chinchulines.glb"},
    {"id": "e2", "cat": "entradas", "name": "Mini Juanvalerio y Guacamole", "ingredientes": "Patacón mini, carne y pollo desmechado", "precio": 15000, "model": "../modelos 3D/mini-juanvalerio-y-guacamole.glb"},
    {"id": "cr1", "cat": "criollo", "name": "Sudado Mixto de Cola y Murillo", "ingredientes": "Arroz, papa, yuca, mazorca", "precio": 49000, "model": "../modelos 3D/sudado-mixto-de-cola-y-murillo.glb"},
    {"id": "sa1", "cat": "saludable", "name": "Wrap de Pollo", "ingredientes": "Tortilla, pollo grille, aguacate", "precio": 26000, "model": "../modelos 3D/wrap-de-pollo.glb"},
    {"id": "bb1", "cat": "bebidas", "name": "Limonada Natural", "ingredientes": "Limonada clásica", "precio": 9000, "model": "../modelos 3D/limonada-natural.glb"},
]


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS menu_categories (
        category_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_key TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        description TEXT,
        accent_color TEXT,
        icon TEXT,
        sort_order INTEGER NOT NULL DEFAULT 0
    )
    """)
    conn.execute("""
    CREATE TABLE IF NOT EXISTS menu_items (
        item_id INTEGER PRIMARY KEY AUTOINCREMENT,
        category_id INTEGER NOT NULL,
        item_key TEXT NOT NULL UNIQUE,
        name TEXT NOT NULL,
        description TEXT,
        ingredients TEXT,
        portion TEXT,
        price REAL NOT NULL DEFAULT 0,
        model_path TEXT,
        is_available INTEGER NOT NULL DEFAULT 1,
        is_popular INTEGER NOT NULL DEFAULT 0,
        is_chef_recommendation INTEGER NOT NULL DEFAULT 0,
        FOREIGN KEY(category_id) REFERENCES menu_categories(category_id) ON DELETE CASCADE
    )
    """)
    conn.execute("DELETE FROM menu_items")
    conn.execute("DELETE FROM menu_categories")

    for index, category in enumerate(INITIAL_CATEGORIES, start=1):
        conn.execute(
            "INSERT INTO menu_categories (category_key, name, description, accent_color, icon, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
            (category["key"], category["label"], category.get("tag"), category.get("accent"), "cup", index),
        )

    category_ids = {}
    for row in conn.execute("SELECT category_id, category_key FROM menu_categories"):
        category_ids[row[1]] = row[0]

    for dish in INITIAL_DISHES:
        category_id = category_ids.get(dish["cat"])
        if not category_id:
            continue
        conn.execute(
            "INSERT INTO menu_items (category_id, item_key, name, description, ingredients, portion, price, model_path, is_available, is_popular, is_chef_recommendation) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (category_id, dish["id"], dish["name"], dish.get("ingredientes"), dish.get("ingredientes"), None, float(dish.get("precio", 0) or 0), dish.get("model"), 1, 0, 0),
        )

    conn.commit()
    conn.close()


def read_menu_data():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    categories = [
        {
            "key": row["category_key"],
            "label": row["name"],
            "tag": row["description"],
            "accent": row["accent_color"],
        }
        for row in conn.execute("SELECT category_key, name, description, accent_color FROM menu_categories ORDER BY sort_order")
    ]
    dishes = [
        {
            "id": row["item_key"],
            "cat": row["category_key"],
            "name": row["name"],
            "ingredientes": row["ingredients"],
            "precio": int(row["price"]),
            "model": row["model_path"],
        }
        for row in conn.execute(
            """
            SELECT mi.item_key, mc.category_key, mi.name, mi.ingredients, mi.price, mi.model_path
            FROM menu_items mi
            JOIN menu_categories mc ON mc.category_id = mi.category_id
            ORDER BY mc.sort_order, mi.item_id
            """
        )
    ]
    conn.close()
    return {"categories": categories, "dishes": dishes}


class MenuHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        path = parsed.path

        if path == "/api/menu":
            payload = read_menu_data()
            body = json.dumps(payload).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return

        if path == "/api/health":
            self.send_json({"ok": True})
            return

        if path in ("/", ""):
            file_path = ROOT / "Untitled-1.html"
        else:
            file_path = ROOT / path.lstrip("/")

        if file_path.exists() and file_path.is_file():
            self.send_response(200)
            self.send_header("Content-Type", self.content_type_for(file_path))
            self.end_headers()
            self.wfile.write(file_path.read_bytes())
            return

        self.send_error(404, "No encontrado")

    def content_type_for(self, path: Path) -> str:
        ext = path.suffix.lower()
        mapping = {
            ".html": "text/html; charset=utf-8",
            ".css": "text/css; charset=utf-8",
            ".js": "application/javascript; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".png": "image/png",
            ".jpg": "image/jpeg",
            ".jpeg": "image/jpeg",
            ".svg": "image/svg+xml",
            ".glb": "model/gltf-binary",
        }
        return mapping.get(ext, "application/octet-stream")

    def send_json(self, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        return


if __name__ == "__main__":
    init_db()
    server = ThreadingHTTPServer(("0.0.0.0", 8000), MenuHandler)
    print("Servidor listo en http://localhost:8000")
    server.serve_forever()
'''

(root / 'Untitled-3.js').write_text(js, encoding='utf-8')
(root / 'server.py').write_text(server, encoding='utf-8')
print('archivos actualizados')
