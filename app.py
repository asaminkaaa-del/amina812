from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from flask import Flask, redirect, render_template, request, session, url_for


app = Flask(__name__)
app.secret_key = "dev-secret-key-change-me"

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"
STORE_FILE = DATA_DIR / "store.json"

LANGUAGES = ("ru", "kz", "en")
DEFAULT_LANG = "ru"

TRANSLATIONS = {
    "ru": {
        "brand_name": "TechNova",
        "catalog": "Каталог",
        "popular": "Популярные товары",
        "search": "Поиск товаров",
        "search_placeholder": "Название, бренд, категория...",
        "categories": "Категории",
        "all_categories": "Все категории",
        "filters": "Фильтры",
        "price": "Цена",
        "brand": "Бренд",
        "all_brands": "Все бренды",
        "from": "от",
        "to": "до",
        "apply": "Применить",
        "buy": "Купить",
        "details": "Подробнее",
        "cart": "Корзина",
        "account": "Личный кабинет",
        "admin": "Админка",
        "add_to_cart": "Добавить в корзину",
        "description": "Описание",
        "quantity": "Количество",
        "total": "Общая цена",
        "checkout": "Оформить заказ",
        "update_cart": "Обновить корзину",
        "empty_cart": "Корзина пока пуста",
        "my_orders": "Мои заказы",
        "profile": "Профиль",
        "name": "Имя",
        "email": "Email",
        "save": "Сохранить",
        "no_orders": "Заказов пока нет",
        "add_product": "Добавить товар",
        "delete": "Удалить",
        "all_orders": "Все заказы",
        "photo_url": "Ссылка на фото",
        "category": "Категория",
        "popular_field": "Популярный товар",
        "added": "Товар добавлен",
        "removed": "Товар удален",
        "order_created": "Заказ оформлен",
        "empty_results": "Товары не найдены",
        "cart_updated": "Корзина обновлена",
    },
    "kz": {
        "brand_name": "TechNova",
        "catalog": "Каталог",
        "popular": "Танымал тауарлар",
        "search": "Тауар іздеу",
        "search_placeholder": "Атауы, бренд, санат...",
        "categories": "Санаттар",
        "all_categories": "Барлық санаттар",
        "filters": "Сүзгілер",
        "price": "Баға",
        "brand": "Бренд",
        "all_brands": "Барлық брендтер",
        "from": "бастап",
        "to": "дейін",
        "apply": "Қолдану",
        "buy": "Сатып алу",
        "details": "Толығырақ",
        "cart": "Себет",
        "account": "Жеке кабинет",
        "admin": "Әкімші",
        "add_to_cart": "Себетке қосу",
        "description": "Сипаттама",
        "quantity": "Саны",
        "total": "Жалпы баға",
        "checkout": "Тапсырыс беру",
        "update_cart": "Себетті жаңарту",
        "empty_cart": "Себет әзірге бос",
        "my_orders": "Менің тапсырыстарым",
        "profile": "Профиль",
        "name": "Аты",
        "email": "Email",
        "save": "Сақтау",
        "no_orders": "Тапсырыс әлі жоқ",
        "add_product": "Тауар қосу",
        "delete": "Жою",
        "all_orders": "Барлық тапсырыстар",
        "photo_url": "Фото сілтемесі",
        "category": "Санат",
        "popular_field": "Танымал тауар",
        "added": "Тауар қосылды",
        "removed": "Тауар жойылды",
        "order_created": "Тапсырыс рәсімделді",
        "empty_results": "Тауар табылмады",
        "cart_updated": "Себет жаңартылды",
    },
    "en": {
        "brand_name": "TechNova",
        "catalog": "Catalog",
        "popular": "Popular products",
        "search": "Product search",
        "search_placeholder": "Name, brand, category...",
        "categories": "Categories",
        "all_categories": "All categories",
        "filters": "Filters",
        "price": "Price",
        "brand": "Brand",
        "all_brands": "All brands",
        "from": "from",
        "to": "to",
        "apply": "Apply",
        "buy": "Buy",
        "details": "Details",
        "cart": "Cart",
        "account": "Account",
        "admin": "Admin",
        "add_to_cart": "Add to cart",
        "description": "Description",
        "quantity": "Quantity",
        "total": "Total",
        "checkout": "Checkout",
        "update_cart": "Update cart",
        "empty_cart": "Your cart is empty",
        "my_orders": "My orders",
        "profile": "Profile",
        "name": "Name",
        "email": "Email",
        "save": "Save",
        "no_orders": "No orders yet",
        "add_product": "Add product",
        "delete": "Delete",
        "all_orders": "All orders",
        "photo_url": "Photo URL",
        "category": "Category",
        "popular_field": "Popular product",
        "added": "Product added",
        "removed": "Product removed",
        "order_created": "Order created",
        "empty_results": "No products found",
        "cart_updated": "Cart updated",
    },
}

CATEGORY_LABELS = {
    "phones": {"ru": "Телефоны", "kz": "Телефондар", "en": "Phones"},
    "laptops": {"ru": "Ноутбуки", "kz": "Ноутбуктер", "en": "Laptops"},
    "tablets": {"ru": "Планшеты", "kz": "Планшеттер", "en": "Tablets"},
    "monitors": {"ru": "Мониторы", "kz": "Мониторлар", "en": "Monitors"},
    "accessories": {"ru": "Аксессуары", "kz": "Аксессуарлар", "en": "Accessories"},
}

SEED_PRODUCTS = [
    {
        "id": "p1",
        "name": "iPhone 15 Pro",
        "brand": "Apple",
        "category": "phones",
        "price": 599990,
        "popular": True,
        "image": "https://images.unsplash.com/photo-1695048133142-1a20484d2569?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Флагманский смартфон с ярким OLED-дисплеем, мощным процессором и профессиональной камерой.",
            "kz": "Жарқын OLED дисплейі, қуатты процессоры және кәсіби камерасы бар флагман смартфон.",
            "en": "A flagship smartphone with a vivid OLED display, powerful processor, and pro-grade camera.",
        },
    },
    {
        "id": "p2",
        "name": "Galaxy S24 Ultra",
        "brand": "Samsung",
        "category": "phones",
        "price": 549990,
        "popular": True,
        "image": "https://images.unsplash.com/photo-1610945265064-0e34e5519bbf?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Большой экран, стилус, высокая автономность и камера для детальных снимков.",
            "kz": "Үлкен экран, стилус, ұзақ жұмыс уақыты және анық түсіретін камера.",
            "en": "A large-screen phone with stylus support, long battery life, and a detailed camera system.",
        },
    },
    {
        "id": "p3",
        "name": "MacBook Air M3",
        "brand": "Apple",
        "category": "laptops",
        "price": 679990,
        "popular": True,
        "image": "https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Тонкий ноутбук для учебы, работы и творчества с тихой работой и долгой батареей.",
            "kz": "Оқу, жұмыс және шығармашылыққа арналған жұқа, тыныш әрі ұзақ қуат ұстайтын ноутбук.",
            "en": "A slim laptop for study, work, and creativity with quiet performance and long battery life.",
        },
    },
    {
        "id": "p4",
        "name": "Lenovo Legion 5",
        "brand": "Lenovo",
        "category": "laptops",
        "price": 489990,
        "popular": False,
        "image": "https://images.unsplash.com/photo-1603302576837-37561b2e2302?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Игровой ноутбук с дискретной видеокартой, быстрым экраном и эффективным охлаждением.",
            "kz": "Дискретті видеокартасы, жылдам экраны және тиімді салқындатуы бар ойын ноутбугі.",
            "en": "A gaming laptop with dedicated graphics, a fast display, and efficient cooling.",
        },
    },
    {
        "id": "p5",
        "name": "iPad Air",
        "brand": "Apple",
        "category": "tablets",
        "price": 319990,
        "popular": True,
        "image": "https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Легкий планшет для заметок, фильмов, учебы и работы с графикой.",
            "kz": "Жазба, фильм, оқу және графикамен жұмысқа арналған жеңіл планшет.",
            "en": "A lightweight tablet for notes, movies, study, and creative work.",
        },
    },
    {
        "id": "p6",
        "name": "Dell UltraSharp 27",
        "brand": "Dell",
        "category": "monitors",
        "price": 229990,
        "popular": False,
        "image": "https://images.unsplash.com/photo-1527443224154-c4a3942d3acf?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "27-дюймовый монитор с четкой картинкой, удобной подставкой и точной цветопередачей.",
            "kz": "Айқын суреті, ыңғайлы тірегі және дәл түс беруі бар 27 дюймдік монитор.",
            "en": "A 27-inch monitor with a crisp picture, ergonomic stand, and accurate colors.",
        },
    },
    {
        "id": "p7",
        "name": "Logitech MX Master 3S",
        "brand": "Logitech",
        "category": "accessories",
        "price": 54990,
        "popular": True,
        "image": "https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Эргономичная мышь для продуктивной работы с точным сенсором и тихими кнопками.",
            "kz": "Дәл сенсоры және тыныш батырмалары бар өнімді жұмысқа арналған эргономикалық тышқан.",
            "en": "An ergonomic productivity mouse with a precise sensor and quiet buttons.",
        },
    },
    {
        "id": "p8",
        "name": "Sony WH-1000XM5",
        "brand": "Sony",
        "category": "accessories",
        "price": 179990,
        "popular": False,
        "image": "https://images.unsplash.com/photo-1618366712010-f4ae9c647dcb?auto=format&fit=crop&w=1200&q=80",
        "description": {
            "ru": "Беспроводные наушники с активным шумоподавлением и чистым звуком.",
            "kz": "Белсенді шуды басуы және таза дыбысы бар сымсыз құлаққап.",
            "en": "Wireless headphones with active noise cancellation and clean sound.",
        },
    },
]


def ensure_store() -> None:
    DATA_DIR.mkdir(exist_ok=True)
    if not STORE_FILE.exists():
        save_store({"products": SEED_PRODUCTS, "orders": []})


def load_store() -> dict:
    ensure_store()
    return json.loads(STORE_FILE.read_text(encoding="utf-8"))


def save_store(store: dict) -> None:
    DATA_DIR.mkdir(exist_ok=True)
    STORE_FILE.write_text(json.dumps(store, ensure_ascii=False, indent=2), encoding="utf-8")


def current_lang() -> str:
    requested = request.args.get("lang")
    if requested in LANGUAGES:
        session["lang"] = requested
    return session.get("lang", DEFAULT_LANG)


@app.context_processor
def inject_globals():
    lang = current_lang()
    return {
        "lang": lang,
        "languages": LANGUAGES,
        "t": TRANSLATIONS[lang],
        "category_labels": CATEGORY_LABELS,
        "cart_count": sum(session.get("cart", {}).values()),
        "format_price": format_price,
    }


def format_price(value: int | float) -> str:
    return f"{int(value):,}".replace(",", " ") + " ₸"


def get_product(product_id: str) -> dict | None:
    store = load_store()
    return next((product for product in store["products"] if product["id"] == product_id), None)


def cart_items() -> tuple[list[dict], int]:
    store = load_store()
    cart = session.get("cart", {})
    products_by_id = {product["id"]: product for product in store["products"]}
    items = []
    total = 0
    for product_id, quantity in cart.items():
        product = products_by_id.get(product_id)
        if not product:
            continue
        subtotal = product["price"] * quantity
        total += subtotal
        items.append({"product": product, "quantity": quantity, "subtotal": subtotal})
    return items, total


@app.route("/")
def index():
    lang = current_lang()
    store = load_store()
    products = store["products"]
    query = request.args.get("q", "").strip().lower()
    category = request.args.get("category", "")
    brand = request.args.get("brand", "")
    min_price = request.args.get("min_price", type=int)
    max_price = request.args.get("max_price", type=int)

    if query:
        products = [
            product
            for product in products
            if query in product["name"].lower()
            or query in product["brand"].lower()
            or query in CATEGORY_LABELS[product["category"]][lang].lower()
        ]
    if category:
        products = [product for product in products if product["category"] == category]
    if brand:
        products = [product for product in products if product["brand"] == brand]
    if min_price is not None:
        products = [product for product in products if product["price"] >= min_price]
    if max_price is not None:
        products = [product for product in products if product["price"] <= max_price]

    all_products = store["products"]
    return render_template(
        "index.html",
        products=products,
        popular_products=[product for product in all_products if product.get("popular")],
        brands=sorted({product["brand"] for product in all_products}),
        selected={"q": request.args.get("q", ""), "category": category, "brand": brand, "min_price": min_price or "", "max_price": max_price or ""},
    )


@app.route("/product/<product_id>")
def product_detail(product_id: str):
    product = get_product(product_id)
    if product is None:
        return redirect(url_for("index"))
    return render_template("product.html", product=product)


@app.post("/cart/add/<product_id>")
def add_to_cart(product_id: str):
    if get_product(product_id) is None:
        return redirect(url_for("index"))
    cart = session.get("cart", {})
    cart[product_id] = cart.get(product_id, 0) + 1
    session["cart"] = cart
    return redirect(request.referrer or url_for("cart"))


@app.route("/cart", methods=["GET", "POST"])
def cart():
    if request.method == "POST":
        cart_data = {}
        for key, value in request.form.items():
            if key.startswith("qty_"):
                quantity = max(0, int(value or 0))
                if quantity:
                    cart_data[key.replace("qty_", "")] = quantity
        session["cart"] = cart_data
        return redirect(url_for("cart"))
    items, total = cart_items()
    return render_template("cart.html", items=items, total=total)


@app.post("/checkout")
def checkout():
    items, total = cart_items()
    if not items:
        return redirect(url_for("cart"))
    store = load_store()
    profile = session.get("profile", {"name": "Guest", "email": "guest@example.com"})
    order = {
        "id": uuid4().hex[:8].upper(),
        "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "customer": profile,
        "items": [
            {
                "product_id": item["product"]["id"],
                "name": item["product"]["name"],
                "price": item["product"]["price"],
                "quantity": item["quantity"],
                "subtotal": item["subtotal"],
            }
            for item in items
        ],
        "total": total,
    }
    store["orders"].append(order)
    save_store(store)
    session["cart"] = {}
    return redirect(url_for("account"))


@app.route("/account", methods=["GET", "POST"])
def account():
    if request.method == "POST":
        session["profile"] = {
            "name": request.form.get("name", "").strip() or "Guest",
            "email": request.form.get("email", "").strip() or "guest@example.com",
        }
        return redirect(url_for("account"))
    store = load_store()
    profile = session.get("profile", {"name": "Guest", "email": "guest@example.com"})
    user_orders = [order for order in store["orders"] if order["customer"].get("email") == profile.get("email")]
    return render_template("account.html", profile=profile, orders=list(reversed(user_orders)))


@app.route("/admin", methods=["GET", "POST"])
def admin():
    store = load_store()
    if request.method == "POST":
        product = {
            "id": uuid4().hex[:8],
            "name": request.form["name"].strip(),
            "brand": request.form["brand"].strip(),
            "category": request.form["category"],
            "price": int(request.form["price"]),
            "popular": request.form.get("popular") == "on",
            "image": request.form["image"].strip(),
            "description": {
                "ru": request.form["description_ru"].strip(),
                "kz": request.form["description_kz"].strip(),
                "en": request.form["description_en"].strip(),
            },
        }
        store["products"].append(product)
        save_store(store)
        return redirect(url_for("admin"))
    return render_template("admin.html", products=store["products"], orders=list(reversed(store["orders"])))


@app.post("/admin/delete/<product_id>")
def delete_product(product_id: str):
    store = load_store()
    store["products"] = [product for product in store["products"] if product["id"] != product_id]
    save_store(store)
    return redirect(url_for("admin"))


if __name__ == "__main__":
    app.run(debug=True)
