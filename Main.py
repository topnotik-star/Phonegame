import json, math, os, random, copy
from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line, Mesh
from kivy.metrics import dp, sp
from kivy.uix.anchorlayout import AnchorLayout
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

VERSION = "БЕТА 0.1"

CLOUD = (.55, .30, .95)
BLUE = (.25, .65, 1)
PINK = (1, .30, .65)
GOLD = (1, .78, .20)
BG = (.05, .03, .10, 1)
BG_TOP = (.12, .05, .22, 1)
BG_BOTTOM = (.02, .01, .05, 1)
ACCENT = (.55, .25, .95, 1)

BRANDS = {
 "Asus": "ROG Phone 8=70,ROG Phone 9 Pro=100",
 "RedMagic": "9 Pro=60,10 Pro=70",
 "Vivo": "X200=60,X200 Pro=85,X200 Ultra=110,X100=48,V40=32,V30=25,Y36=13,Y100=17,iQOO 13=55,iQOO Neo 10=35",
 "Apple": "iPhone SE=25,iPhone 11=18,iPhone 12=24,iPhone 13=35,iPhone 14=45,iPhone 15=60,iPhone 15 Pro=80,iPhone 16=70,iPhone 16 Pro=95,iPhone 16 Pro Max=115",
 "Samsung": "Galaxy A15=12,Galaxy A35=22,Galaxy A55=30,Galaxy S22=30,Galaxy S23=42,Galaxy S24=55,Galaxy S25=70,Galaxy S25 Ultra=105,Galaxy Z Flip6=65,Galaxy Z Fold6=125",
 "Xiaomi": "Redmi 13C=8,Redmi Note 13=15,Redmi Note 14 Pro=25,Poco X6=23,Poco F6=30,Xiaomi 13T=35,Xiaomi 14=55,Xiaomi 14 Ultra=95,Xiaomi 15=65,Mix Fold 4=110",
 "Nothing": "Phone 1=20,Phone 2=35,Phone 2a=27,Phone 3a=32,Phone 3=65,CMF Phone 1=17",
 "Honor": "X8b=15,90=25,200=35,200 Pro=45,Magic6 Pro=70,Magic V3=120",
 "Google": "Pixel 6=20,Pixel 7=28,Pixel 8=42,Pixel 8 Pro=58,Pixel 9=65,Pixel 9 Pro=85",
 "OnePlus": "Nord CE4=22,Nord 4=32,12R=40,12=55,13=68,Open=100",
 "Realme": "C55=10,C67=12,12 Pro=25,GT 6=40,GT 7 Pro=55",
 "Huawei": "Nova 12=30,P60 Pro=60,Pura 70=55,Pura 70 Ultra=100,Mate 60 Pro=80",
 "Oppo": "A78=14,Reno 12=32,Find X7=60,Find X8 Pro=85",
 "Tecno": "Spark 20=9,Camon 30=18,Phantom V Fold=60",
 "Infinix": "Hot 40=9,Note 40=15,GT 20 Pro=23",
 "Sony": "Xperia 10 VI=30,Xperia 5 V=65,Xperia 1 VI=95",
 "Motorola": "G84=18,Edge 50=32,Razr 50 Ultra=80",
}

MEMORY = {"128 ГБ": 1.0, "256 ГБ": 1.12, "512 ГБ": 1.3, "1 ТБ": 1.55}
COLORS = ["чёрный", "белый", "синий", "фиолетовый", "зелёный", "розовый"]

PHONES = []
for brand, text in BRANDS.items():
    for item in text.split(","):
        model, price = item.rsplit("=", 1)
        for mem, k in MEMORY.items():
            for color in COLORS:
                PHONES.append({"name": f"{brand} {model} {mem} {color}", "value": int(int(price) * 1000 * k)})

for name, price in (("Nokia 3310", 3000), ("Nokia N95", 9000), ("Motorola RAZR V3", 7000),
                    ("Siemens A52", 1500), ("Sony Ericsson W810i", 5000), ("BlackBerry Bold", 8000),
                    ("Nokia 8800 Sirocco", 45000), ("iPhone 2G", 150000)):
    for color in COLORS:
        PHONES.append({"name": f"Ретро {name} {color}", "value": price})

def has(*words):
    return lambda p: any(w in p["name"] for w in words)

CASES = {}
for title, color, test in (
        ("Бюджетный", (.60, .60, .68), lambda p: p["value"] < 30000),
        ("Средний", BLUE, lambda p: 30000 <= p["value"] < 70000),
        ("Флагманский", GOLD, lambda p: p["value"] >= 70000),
        ("Ретро", (.9, .55, .2), has("Ретро")),
        ("Игровой", (1, .25, .3), has("ROG", "RedMagic", "iQOO", "Poco", "GT ")),
        ("Камерофоны", (.2, .9, .8), has("Ultra", " Pro", "Pura")),
        ("Складные", PINK, has("Fold", "Flip", "Razr", "OnePlus Open", "Magic V", "Phantom V")),
        ("Яблочный", (.85, .85, .9), has("iPhone")),
        ("Samsung", (.3, .45, 1), has("Samsung")),
        ("Китайский", (1, .4, .2), has("Vivo", "Xiaomi", "Honor", "Realme", "Oppo", "Tecno", "Infinix", "Huawei")),
        ("Фиолетовый", CLOUD, has("фиолетовый")),
        ("Мистический", (.4, 1, .4), lambda p: True),
        ("Всё или ничего", (1, .1, .5), lambda p: p["value"] < 12000 or p["value"] > 120000)):
    pool = [p for p in PHONES if test(p)]
    CASES[title] = (max(100, int(sum(p["value"] for p in pool) / len(pool) / 100) * 100), pool, color)

CAMERA_SHAPES = ["Капсула", "Квадрат", "Круг", "Прямоугольник", "Ромб", "Сердце", "Без рамки"]

CAMERA_POSITIONS = {
    "Сверху слева": [0.0, 1.0],
    "Сверху по центру": [0.5, 1.0],
    "Сверху справа": [1.0, 1.0],
    "По центру": [0.5, 0.5],
    "Снизу слева": [0.0, 0.0],
    "Снизу по центру": [0.5, 0.0],
    "Снизу справа": [1.0, 0.0],
}

DEFAULT_CAMERA = {
    "lenses": [[0.38, 0.35, 0.14], [0.38, 0.68, 0.14]],
    "module_size": 0.36,
    "module_shape": "Капсула",
    "module_pos": [0.0, 1.0],
}

FACTORY_TIMES = {1: 4.0, 2: 3.0, 3: 2.0, 4: 1.2, 5: 0.8}

def factory_upgrade_cost(level):
    return 5000 * level * level

PARTS = {
 "Корпус": {"Фиолетовый пластик": 1000, "Чёрное стекло": 3000, "Белое стекло": 3000, "Титан": 9000,
            "Розовое стекло": 3000, "Синий алюминий": 4000, "Зелёная кожа": 5000, "Дерево": 6000,
            "Золото": 30000, "Карбон": 8000},
 "Экран": {"IPS 90 Гц": 3000, "AMOLED 120 Гц": 8000, "LTPO 144 Гц": 15000},
 "Процессор": {"Unisoc SC9863A": 800, "Unisoc T606": 1200, "Unisoc T612": 1400, "Unisoc T616": 1600,
               "Unisoc T619": 1900, "Unisoc T760": 3500, "Unisoc T820": 5000, "Helio G36": 1000,
               "Helio G85": 1800, "Helio G99": 3000, "Dimensity 6100+": 3500, "Dimensity 7300": 6000,
               "Dimensity 8300": 10000, "Dimensity 8400": 13000, "Dimensity 9300": 20000,
               "Dimensity 9400": 25000, "Dimensity 9500": 30000, "Snapdragon 4 Gen 2": 3000,
               "Snapdragon 6 Gen 3": 5500, "Snapdragon 7 Gen 3": 9000, "Snapdragon 7+ Gen 3": 12000,
               "Snapdragon 8s Gen 3": 16000, "Snapdragon 8 Gen 2": 17000, "Snapdragon 8 Gen 3": 21000,
               "Snapdragon 8 Elite": 27000, "Snapdragon 8 Elite Gen 5": 33000, "Exynos 1380": 5500,
               "Exynos 1580": 8000, "Exynos 2400": 18000, "Exynos 2500": 23000, "Apple A15": 14000,
               "Apple A16": 18000, "Apple A17 Pro": 24000, "Apple A18": 26000, "Apple A18 Pro": 30000,
               "Apple A19 Pro": 36000, "Tensor G3": 14000, "Tensor G4": 18000, "Tensor G5": 24000,
               "Kirin 8000": 9000, "Kirin 9010": 20000, "Kirin 9020": 26000, "Xiaomi XRING O1": 28000},
 "Батарея": {"4000 мАч": 1000, "5500 мАч": 2500, "7000 мАч": 4500},
 "Память": {"128 ГБ": 2000, "512 ГБ": 7000, "1 ТБ": 13000},
 "Подсветка": {"Нет": 0, "Кольцо": 2000, "Полоски": 3500, "Глифы": 6000, "Рамка": 4000, "Точки": 3000, "Сердце": 4500},
 "Цвет огней": {"Белый": 0, "Фиолетовый": 500, "Голубой": 500, "Красный": 500, "Зелёный": 500,
                "Жёлтый": 500, "Розовый": 500, "Оранжевый": 500},
 "Оперативка": {"4 ГБ": 1000, "8 ГБ": 2500, "12 ГБ": 4500, "16 ГБ": 7000, "24 ГБ": 12000},
 "Размер экрана": {"6.1 дюйма": 0, "6.7 дюйма": 1500, "6.9 дюйма": 2500},
 "Фронталка": {"8 Мп": 500, "32 Мп": 2000, "50 Мп": 3500},
 "Зарядка": {"18 Вт": 300, "67 Вт": 1500, "120 Вт": 3000, "200 Вт": 6000},
 "Беспроводная зарядка": {"Нет": 0, "Есть": 2000},
 "Охлаждение": {"Обычное": 0, "Паровая камера": 2000, "Вентилятор": 4000},
 "Звук": {"Моно": 0, "Стерео": 1200, "Hi-Fi стерео": 3500},
 "Защита от воды": {"Нет": 0, "IP54": 800, "IP68": 3000, "IP69": 4500},
 "Сканер пальца": {"Сбоку": 300, "Под экраном": 2000, "Ультразвуковой": 4000},
 "Система": {"Android": 0, "Фиолетовая оболочка": 1500},
}

BODY = {
    "Фиолетовый пластик": (.45, .2, .75), "Чёрное стекло": (.05, .05, .07),
    "Белое стекло": (.88, .88, .92), "Титан": (.5, .48, .45),
    "Розовое стекло": (.95, .6, .75), "Синий алюминий": (.2, .35, .75),
    "Зелёная кожа": (.15, .4, .28), "Дерево": (.55, .34, .18),
    "Золото": (.85, .68, .3), "Карбон": (.16, .16, .18)
}
LIGHT = {
    "Белый": (1, 1, 1), "Фиолетовый": (.75, .35, 1), "Голубой": (.2, .9, 1),
    "Красный": (1, .2, .25), "Зелёный": (.3, 1, .4), "Жёлтый": (1, .9, .2),
    "Розовый": (1, .4, .75), "Оранжевый": (1, .55, .1)
}

RARITY = ((15000, "Обычный", (.60, .60, .68)), (35000, "Редкий", BLUE), (70000, "Эпический", (.70, .35, 1)),
          (100000, "Мифический", PINK), (10**9, "Легендарный", GOLD))

def rarity(value):
    return next((name, color) for limit, name, color in RARITY if value < limit)

def tint_for(value):
    return GOLD if value >= 70000 else PINK if value >= 30000 else BLUE

def camera_cost(cam):
    if isinstance(cam, dict):
        lenses = cam.get("lenses", [])
        total_r = sum(float(l[2]) for l in lenses if len(l) >= 3)
        return 2000 + len(lenses) * 2500 + int(total_r * 10000)
    return 9000

def enrich_phone(phone):
    if "Корпус" in phone and "camera" in phone and isinstance(phone["camera"], dict):
        phone["camera"].setdefault("module_shape", "Капсула")
        phone["camera"].setdefault("module_size", 0.36)
        phone["camera"].setdefault("lenses", [[0.38, 0.35, 0.14], [0.38, 0.68, 0.14]])
        phone["camera"].setdefault("module_pos", [0.0, 1.0])
        return phone

    name = phone.get("name", "").lower()
    if "чёрный" in name or "черный" in name:
        phone["Корпус"] = "Чёрное стекло"
    elif "белый" in name:
        phone["Корпус"] = "Белое стекло"
    elif "синий" in name:
        phone["Корпус"] = "Синий алюминий"
    elif "фиолетовый" in name:
        phone["Корпус"] = "Фиолетовый пластик"
    elif "зелёный" in name or "зеленый" in name:
        phone["Корпус"] = "Зелёная кожа"
    elif "розовый" in name:
        phone["Корпус"] = "Розовое стекло"
    else:
        phone.setdefault("Корпус", "Фиолетовый пластик")

    if "camera" not in phone or not isinstance(phone["camera"], dict):
        if "ultra" in name or "200" in name:
            phone["camera"] = {
                "lenses": [[0.32, 0.32, 0.15], [0.68, 0.32, 0.15], [0.32, 0.68, 0.15], [0.68, 0.68, 0.15]],
                "module_size": 0.42, "module_shape": "Квадрат", "module_pos": [0.0, 1.0]
            }
        elif "pro" in name or "max" in name:
            phone["camera"] = {
                "lenses": [[0.38, 0.25, 0.14], [0.38, 0.52, 0.14], [0.38, 0.78, 0.14]],
                "module_size": 0.36, "module_shape": "Капсула", "module_pos": [0.0, 1.0]
            }
        elif "fold" in name or "flip" in name or "razr" in name:
            phone["camera"] = {
                "lenses": [[0.35, 0.35, 0.13], [0.35, 0.7, 0.13]],
                "module_size": 0.34, "module_shape": "Капсула", "module_pos": [0.0, 1.0]
            }
        else:
            phone["camera"] = {
                "lenses": [list(x) for x in DEFAULT_CAMERA["lenses"]],
                "module_size": DEFAULT_CAMERA["module_size"],
                "module_shape": DEFAULT_CAMERA["module_shape"],
                "module_pos": list(DEFAULT_CAMERA["module_pos"]),
            }

    if "Подсветка" not in phone:
        if "rog" in name or "redmagic" in name or "iqoo" in name:
            phone["Подсветка"] = "Рамка"
            phone["Цвет огней"] = "Красный"
        elif "nothing" in name or "cmf" in name:
            phone["Подсветка"] = "Глифы"
            phone["Цвет огней"] = "Белый"
        else:
            phone["Подсветка"] = "Нет"
            phone["Цвет огней"] = "Белый"
    phone.setdefault("Цвет огней", "Белый")
    return phone

class Phone3D(Widget):
    def __init__(self, phone=None, show_front=False, **kw):
        kw.setdefault("size_hint", (None, None))
        super().__init__(**kw)
        self.phone = enrich_phone(phone) if phone else enrich_phone({"name": "Мой телефон", "value": 15000})
        self.show_front = show_front
        self.bind(pos=self.draw, size=self.draw)

    def set_phone(self, phone):
        self.phone = enrich_phone(phone)
        self.draw()

    def draw(self, *args):
        self.canvas.clear()
        p = self.phone
        body = BODY.get(p.get("Корпус", "Фиолетовый пластик"), (.45, .2, .75))
        rarity_color = rarity(p.get("value", 0))[1]

        base = min(self.width * 0.44, self.height * 0.42)
        w = base
        h = base * 2.08
        d = base * 0.11

        cx = self.center_x
        cy = self.center_y
        x = cx - w / 2 - d / 2
        y = cy - h / 2 - d / 2

        side = tuple(c * 0.52 for c in body) + (1.0,)
        top = tuple(min(1.0, c * 1.4) for c in body) + (1.0,)

        with self.canvas:
            Color(*rarity_color, 0.14)
            Ellipse(pos=(cx - w * 0.9, cy - h * 0.55), size=(w * 1.8, h * 1.1))

            Color(0, 0, 0, 0.45)
            Ellipse(pos=(x - dp(4), y - dp(12)), size=(w + d * 2 + dp(8), dp(14)))
            Color(0, 0, 0, 0.25)
            Ellipse(pos=(x - dp(2), y - dp(6)), size=(w + d * 2 + dp(4), dp(8)))

            Color(*side)
            Mesh(vertices=[
                x + w, y, 0, 0, *side,
                x + w + d, y + d, 0, 0, *side,
                x + w + d, y + h + d, 0, 0, *side,
                x + w, y + h, 0, 0, *side,
            ], indices=[0, 1, 2, 2, 3, 0])

            Color(*top)
            Mesh(vertices=[
                x, y + h, 0, 0, *top,
                x + w, y + h, 0, 0, *top,
                x + w + d, y + h + d, 0, 0, *top,
                x + d, y + h + d, 0, 0, *top,
            ], indices=[0, 1, 2, 2, 3, 0])

            Color(*body, 1)
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[dp(13)])
            Color(1, 1, 1, 0.12)
            RoundedRectangle(pos=(x + dp(3), y + dp(3)), size=(w - dp(6), h - dp(6)), radius=[dp(10)])
            Color(*rarity_color, 0.55)
            Line(rounded_rectangle=(x + dp(1), y + dp(1), w - dp(2), h - dp(2), dp(13)), width=dp(1.2))

            if self.show_front:
                self._draw_front(x, y, w, h)
            else:
                self._draw_back_camera(x, y, w, h)
                self._draw_lights(x, y, w, h)

    def _draw_front(self, x, y, w, h):
        pad = dp(4)
        sx, sy, sw, sh = x + pad, y + pad, w - pad * 2, h - pad * 2
        Color(0.02, 0.02, 0.06, 1)
        RoundedRectangle(pos=(sx, sy), size=(sw, sh), radius=[dp(10)])
        Color(0.35, 0.12, 0.65, 0.85)
        RoundedRectangle(pos=(sx + dp(2), sy + sh * 0.25), size=(sw - dp(4), sh * 0.65), radius=[dp(8)])
        Color(0.1, 0.55, 0.95, 0.55)
        Ellipse(pos=(sx - dp(4), sy + sh * 0.1), size=(sw * 1.3, sh * 0.45))
        Color(1, 0.3, 0.65, 0.35)
        Ellipse(pos=(sx + sw * 0.2, sy + sh * 0.55), size=(sw * 0.8, sh * 0.35))

        cx = sx + sw / 2
        front_cam = self.phone.get("Фронталка", "8 Мп")
        if front_cam in ("32 Мп", "50 Мп"):
            Color(0, 0, 0, 1)
            RoundedRectangle(pos=(cx - dp(14), sy + sh - dp(10)), size=(dp(28), dp(7)), radius=[dp(3.5)])
            Color(0.15, 0.15, 0.25)
            Ellipse(pos=(cx + dp(6), sy + sh - dp(9)), size=(dp(5), dp(5)))
        else:
            Color(0, 0, 0, 1)
            Ellipse(pos=(cx - dp(3), sy + sh - dp(9)), size=(dp(6), dp(6)))
            Color(0.2, 0.3, 0.6)
            Ellipse(pos=(cx - dp(1.5), sy + sh - dp(7.5)), size=(dp(3), dp(3)))
        Color(1, 1, 1, 0.08)
        Line(points=[sx + dp(4), sy + sh * 0.3, sx + sw * 0.7, sy + sh - dp(6)], width=dp(3))

    def _draw_back_camera(self, x, y, w, h):
        cam = self.phone.get("camera") or DEFAULT_CAMERA
        lenses = cam.get("lenses", [])
        if not lenses:
            return
        msize = float(cam.get("module_size", 0.36))
        shape = cam.get("module_shape", "Капсула")

        mw = w * msize
        mh = mw * 0.68 if shape == "Прямоугольник" else mw

        pad = dp(5)
        pos = cam.get("module_pos", [0.0, 1.0])
        px = max(0.0, min(1.0, float(pos[0])))
        py = max(0.0, min(1.0, float(pos[1])))
        span_x = max(0.0, (w - mw) - pad * 2)
        span_y = max(0.0, (h - mh) - pad * 2)
        mx = x + pad + px * span_x
        my = y + pad + py * span_y

        if shape != "Без рамки":
            Color(0.04, 0.04, 0.07, 0.96)
            if shape == "Круг":
                Ellipse(pos=(mx, my), size=(mw, mw))
                Color(0.35, 0.35, 0.45, 0.6)
                Line(circle=(mx + mw / 2, my + mw / 2, mw / 2), width=dp(1))
            elif shape == "Ромб":
                pts = [mx + mw / 2, my, mx + mw, my + mh / 2,
                       mx + mw / 2, my + mh, mx, my + mh / 2]
                Mesh(vertices=[
                    pts[0], pts[1], 0, 0, 0.04, 0.04, 0.07, 1,
                    pts[2], pts[3], 0, 0, 0.04, 0.04, 0.07, 1,
                    pts[4], pts[5], 0, 0, 0.04, 0.04, 0.07, 1,
                    pts[6], pts[7], 0, 0, 0.04, 0.04, 0.07, 1,
                ], indices=[0, 1, 2, 2, 3, 0])
                Color(0.35, 0.35, 0.45, 0.6)
                Line(points=pts + pts[:2], width=dp(1))
            elif shape == "Сердце":
                hpts = []
                for i in range(33):
                    t = i * 2 * math.pi / 32
                    hx = 16 * math.sin(t) ** 3
                    hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
                    hpts += [mx + mw / 2 + hx * (mw / 38), my + mh / 2 + hy * (mh / 38)]
                Color(0.04, 0.04, 0.07, 0.96)
                Line(points=hpts, width=dp(max(4, mw * 0.25)))
                Color(0.35, 0.35, 0.45, 0.6)
                Line(points=hpts, width=dp(1))
            elif shape == "Квадрат":
                RoundedRectangle(pos=(mx, my), size=(mw, mh), radius=[dp(5)])
                Color(0.35, 0.35, 0.45, 0.55)
                Line(rounded_rectangle=(mx, my, mw, mh, dp(5)), width=dp(1))
            elif shape == "Прямоугольник":
                RoundedRectangle(pos=(mx, my), size=(mw, mh), radius=[dp(6)])
                Color(0.35, 0.35, 0.45, 0.55)
                Line(rounded_rectangle=(mx, my, mw, mh, dp(6)), width=dp(1))
            else:
                RoundedRectangle(pos=(mx, my), size=(mw, mh), radius=[dp(10)])
                Color(0.35, 0.35, 0.45, 0.55)
                Line(rounded_rectangle=(mx, my, mw, mh, dp(10)), width=dp(1))

        for lens in lenses:
            lx, ly, lr = float(lens[0]), float(lens[1]), float(lens[2])
            cx = mx + lx * mw
            cy = my + ly * mh
            r = lr * mw * 0.58
            Color(0.28, 0.28, 0.36)
            Ellipse(pos=(cx - r - dp(1), cy - r - dp(1)), size=(2 * r + dp(2), 2 * r + dp(2)))
            Color(0.12, 0.12, 0.18)
            Ellipse(pos=(cx - r, cy - r), size=(2 * r, 2 * r))
            Color(0.02, 0.02, 0.05)
            Ellipse(pos=(cx - r * 0.82, cy - r * 0.82), size=(r * 1.64, r * 1.64))
            Color(0.45, 0.25, 0.9, 0.65)
            Ellipse(pos=(cx - r * 0.45, cy + r * 0.05), size=(r * 0.75, r * 0.5))
            Color(1, 1, 1, 0.75)
            Ellipse(pos=(cx - r * 0.4, cy + r * 0.35), size=(r * 0.3, r * 0.22))

    def _draw_lights(self, x, y, w, h):
        kind = self.phone.get("Подсветка", "Нет")
        if kind == "Нет":
            return
        color = LIGHT.get(self.phone.get("Цвет огней", "Белый"), (1, 1, 1))
        cx = x + w / 2

        if kind == "Кольцо":
            for off, alpha in ((0, .85), (dp(3), .35)):
                Color(*color, alpha)
                Line(circle=(cx, y + h * 0.4, w * 0.33 + off), width=dp(2.4))
        elif kind == "Полоски":
            for i in range(3):
                yy = y + h * (0.28 + i * 0.14)
                Color(*color, 0.9)
                Line(points=[x + dp(12), yy, x + w - dp(12), yy + dp(2)], width=dp(2.4))
        elif kind == "Рамка":
            Color(*color, 0.78)
            Line(rounded_rectangle=(x + dp(3), y + dp(3), w - dp(6), h - dp(6), dp(10)), width=dp(1.8))
            Color(*color, 0.28)
            Line(rounded_rectangle=(x + dp(5), y + dp(5), w - dp(10), h - dp(10), dp(9)), width=dp(1))
        elif kind == "Точки":
            for i in range(24):
                px = x + dp(12) + (i % 4) * (w - dp(24)) / 3
                py = y + dp(16) + (i // 4) * (h - dp(36)) / 5
                Color(*color, 0.9)
                Ellipse(pos=(px - dp(2.2), py - dp(2.2)), size=(dp(4.4), dp(4.4)))
        elif kind == "Сердце":
            pts = []
            for i in range(41):
                t = i * 2 * math.pi / 40
                hx = 16 * math.sin(t) ** 3
                hy = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
                pts += [cx + hx * w * 0.027, y + h * 0.4 + hy * w * 0.027]
            Color(*color, 0.92)
            Line(points=pts, width=dp(2.4))
            Color(*color, 0.32)
            Line(circle=(cx, y + h * 0.4, w * 0.31), width=dp(1))
        elif kind == "Глифы":
            Color(*color, 0.9)
            Line(circle=(cx, y + h * 0.42, w * 0.32, 30, 330), width=dp(2))
            Line(points=[x + w - dp(16), y + h - dp(16), x + w - dp(6), y + h - dp(38)], width=dp(2))
            Line(points=[cx, y + dp(13), cx, y + dp(36)], width=dp(2))
            Ellipse(pos=(cx - dp(3), y + dp(6)), size=(dp(6), dp(6)))

class CameraEditor(Widget):
    GRID = 4

    def __init__(self, camera, on_change=None, **kw):
        kw.setdefault("size_hint_y", None)
        kw.setdefault("height", dp(210))
        super().__init__(**kw)
        self.camera = camera
        self.on_change = on_change
        self.active_idx = None
        self._start_pos = None
        self._moved = False
        self.bind(pos=self.draw, size=self.draw)

    def _geo(self):
        m = dp(10)
        size = max(dp(100), min(self.width, self.height) - m * 2)
        return self.center_x - size / 2, self.center_y - size / 2, size

    def draw(self, *args):
        self.canvas.clear()
        x, y, size = self._geo()
        with self.canvas:
            Color(0.06, 0.03, 0.12, 1)
            RoundedRectangle(pos=(x, y), size=(size, size), radius=[dp(16)])
            Color(*CLOUD, 0.65)
            Line(rounded_rectangle=(x, y, size, size, dp(16)), width=dp(1.6))
            Color(1, 1, 1, 0.08)
            step = size / self.GRID
            for i in range(1, self.GRID):
                Line(points=[x + step * i, y, x + step * i, y + size], width=dp(0.6))
                Line(points=[x, y + step * i, x + size, y + step * i], width=dp(0.6))

            for idx, lens in enumerate(self.camera.get("lenses", [])):
                lx, ly, lr = float(lens[0]), float(lens[1]), float(lens[2])
                cx = x + lx * size
                cy = y + ly * size
                r = max(dp(10), lr * size * 0.55)
                if idx == self.active_idx:
                    Color(*GOLD, 0.4)
                    Ellipse(pos=(cx - r * 1.35, cy - r * 1.35), size=(r * 2.7, r * 2.7))
                else:
                    Color(*PINK, 0.22)
                    Ellipse(pos=(cx - r * 1.25, cy - r * 1.25), size=(r * 2.5, r * 2.5))
                Color(0.32, 0.32, 0.42)
                Ellipse(pos=(cx - r, cy - r), size=(r * 2, r * 2))
                Color(0.04, 0.04, 0.09)
                Ellipse(pos=(cx - r * 0.84, cy - r * 0.84), size=(r * 1.68, r * 1.68))
                Color(0.5, 0.28, 0.95, 0.7)
                Ellipse(pos=(cx - r * 0.4, cy + r * 0.05), size=(r * 0.6, r * 0.42))
                Color(1, 1, 1, 0.8)
                Ellipse(pos=(cx - r * 0.35, cy + r * 0.28), size=(r * 0.28, r * 0.22))

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos):
            return False
        x, y, size = self._geo()
        cx = (touch.x - x) / size
        cy = (touch.y - y) / size
        if cx < 0 or cx > 1 or cy < 0 or cy > 1:
            return False
        lenses = self.camera.setdefault("lenses", [])
        hit = None
        for i, l in enumerate(lenses):
            if abs(float(l[0]) - cx) < 0.13 and abs(float(l[1]) - cy) < 0.13:
                hit = i
                break
        self.active_idx = hit
        self._start_pos = (cx, cy)
        self._moved = False
        touch.grab(self)
        self.draw()
        return True

    def on_touch_move(self, touch):
        if touch.grab_current is not self:
            return False
        if self.active_idx is None:
            return True
        x, y, size = self._geo()
        cx = max(0.14, min(0.86, (touch.x - x) / size))
        cy = max(0.14, min(0.86, (touch.y - y) / size))
        lenses = self.camera["lenses"]
        lr = float(lenses[self.active_idx][2])
        lenses[self.active_idx] = [round(cx, 2), round(cy, 2), lr]
        if self._start_pos and (abs(cx - self._start_pos[0]) > 0.08 or abs(cy - self._start_pos[1]) > 0.08):
            self._moved = True
        self.draw()
        return True

    def on_touch_up(self, touch):
        if touch.grab_current is not self:
            return False
        touch.ungrab(self)
        x, y, size = self._geo()
        cx = max(0.14, min(0.86, (touch.x - x) / size))
        cy = max(0.14, min(0.86, (touch.y - y) / size))
        lenses = self.camera.setdefault("lenses", [])
        if not self._moved:
            if self.active_idx is not None:
                lr = float(lenses[self.active_idx][2])
                if lr >= 0.21:
                    lenses.pop(self.active_idx)
                else:
                    lenses[self.active_idx][2] = round(lr + 0.04, 2)
            else:
                if len(lenses) < 8:
                    gx = round(cx * self.GRID) / self.GRID
                    gy = round(cy * self.GRID) / self.GRID
                    lenses.append([gx, gy, 0.12])
        self.active_idx = None
        self.draw()
        if self.on_change:
            self.on_change()
        return True

class GradientBox(BoxLayout):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.bind(pos=self._update_bg, size=self._update_bg)

    def _update_bg(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(1, 1, 1, 1)
            Mesh(vertices=[
                self.x, self.y, 0, 0, *BG_BOTTOM,
                self.x + self.width, self.y, 0, 0, *BG_BOTTOM,
                self.x + self.width, self.y + self.height, 0, 0, *BG_TOP,
                self.x, self.y + self.height, 0, 0, *BG_TOP,
            ], indices=[0, 1, 2, 2, 3, 0])

class CustomProgressBar(Widget):
    def __init__(self, color=GOLD, **kw):
        super().__init__(**kw)
        self.color = color
        self.value = 0.0
        self.bind(pos=self.draw, size=self.draw)

    def set_value(self, v):
        self.value = max(0.0, min(1.0, float(v)))
        self.draw()

    def draw(self, *args):
        self.canvas.clear()
        with self.canvas:
            Color(1, 1, 1, 0.12)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self.height / 2])
            if self.value > 0.0:
                Color(*self.color, 1)
                w = max(self.height, self.width * self.value)
                RoundedRectangle(pos=self.pos, size=(w, self.height), radius=[self.height / 2])

class Card:
    tint = CLOUD
    def setup(self):
        self.background_normal = self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.color = (1, 1, 1, 1)
        self.bold = True
        self.halign = "center"
        self.valign = "middle"
        self.bind(pos=self.paint, size=self.paint, state=self.paint)
        self.bind(size=lambda i, v: setattr(i, "text_size", (v[0] - dp(14), v[1])))

    def paint(self, *args):
        down = self.state == "down"
        self.canvas.before.clear()
        with self.canvas.before:
            Color(0, 0, 0, 0.35)
            RoundedRectangle(pos=(self.x + dp(2), self.y - dp(2)), size=self.size, radius=[dp(14)])
            Color(*self.tint, .32 if down else .15)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])
            Color(*self.tint, 1)
            Line(rounded_rectangle=(self.x + 1, self.y + 1, self.width - 2, self.height - 2, dp(14)), width=dp(1.4))

class CardButton(Card, Button):
    def __init__(self, tint=CLOUD, **kw):
        super().__init__(**kw)
        self.tint = tint
        self.setup()

class CardOption(Card, SpinnerOption):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.height = dp(50)
        self.setup()
    def paint(self, *args):
        super().paint()
        with self.canvas.before:
            Color(.10, .06, .18, 1)
            Rectangle(pos=self.pos, size=self.size)
            Color(*self.tint, 1)
            Line(rectangle=(self.x, self.y, self.width, self.height))

class CardSpinner(Card, Spinner):
    def __init__(self, **kw):
        super().__init__(option_cls=CardOption, **kw)
        self.setup()

def label(text, h=32, size=15, color=(1, 1, 1, 1)):
    w = Label(text=text, size_hint_y=None, height=dp(h), font_size=sp(size), bold=True,
              halign="center", valign="middle", color=color)
    w.bind(size=lambda i, s: setattr(i, "text_size", s))
    return w

def button(text, action, h=68, tint=CLOUD):
    b = CardButton(tint=tint, text=text, size_hint_y=None, height=dp(h), font_size=sp(14))
    b.bind(on_release=lambda i: action())
    return b

def centered_3d(phone, w=dp(86), h=dp(104), show_front=False):
    anchor = AnchorLayout(anchor_x="center", anchor_y="center",
                          size_hint=(None, None), size=(w, h))
    p3d = Phone3D(phone, show_front=show_front, size_hint=(None, None), size=(w, h))
    anchor.add_widget(p3d)
    return anchor, p3d

class PhoneGame(App):
    def build(self):
        Window.clearcolor = BG
        self.title = f"PhoneGame {VERSION}"
        self.path = os.path.join(self.user_data_dir, "save.json")
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {"money": 100000, "items": [], "market": []}
        self.data.setdefault("money", 100000)
        self.data.setdefault("items", [])
        self.data.setdefault("market", [])
        self.data.setdefault("factory", {
            "level": 1, "template": "Своя сборка", "qty": 3, "auto_sell": False
        })
        if not self.data["market"]:
            self.new_market()

        self.choice = {}
        for k, v in PARTS.items():
            self.choice[k] = next(iter(v))
        self.choice["Камера"] = {
            "lenses": [list(l) for l in DEFAULT_CAMERA["lenses"]],
            "module_size": DEFAULT_CAMERA["module_size"],
            "module_shape": DEFAULT_CAMERA["module_shape"],
            "module_pos": list(DEFAULT_CAMERA["module_pos"]),
        }
        self.phone_name = "Мой телефон"
        self.page = 0

        self.prod = {
            "active": False, "event": None, "template": None,
            "total": 0, "done": 0, "unit_time": 4.0, "elapsed": 0.0, "auto_sell": False
        }
        self._rand_template = None

        root = GradientBox(orientation="vertical", padding=dp(8), spacing=dp(6))

        self.top = button("", lambda: None, 66, PINK)
        self.top.font_size = sp(17)
        root.add_widget(self.top)

        scroll = ScrollView()
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        self.body.bind(minimum_height=self.body.setter("height"))
        scroll.add_widget(self.body)
        root.add_widget(scroll)

        nav = BoxLayout(size_hint_y=None, height=dp(62), spacing=dp(3))
        self.tabs = {}
        for title, screen in (("Кейсы", self.cases), ("Мои", self.inventory),
                              ("Авито", self.market), ("Сборка", self.builder),
                              ("Завод", self.factory)):
            tab = button(title, lambda s=screen: self.show(s), 58)
            tab.font_size = sp(12)
            self.tabs[screen.__name__] = tab
            nav.add_widget(tab)
        root.add_widget(nav)

        self.show(self.cases)
        return root

    def show(self, screen, message=""):
        self.screen = screen
        self.body.clear_widgets()
        self.top.text = f"Баланс: {self.data['money']} руб.  |  {VERSION}"
        if message:
            self.body.add_widget(label(message, 64, 14, (*GOLD, 1)))
        screen()
        for key, tab in self.tabs.items():
            tab.tint = GOLD if key == screen.__name__ else CLOUD
            tab.paint()
        self.body.opacity = 0
        Animation(opacity=1, duration=.22).start(self.body)
        self.save()

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.data, f, ensure_ascii=False)
        except OSError:
            pass

    def pay(self, cost):
        if self.data["money"] < cost:
            self.show(self.screen, "Не хватает денег!")
            return False
        self.data["money"] -= cost
        return True

    def cases(self):
        self.body.add_widget(label(f"Телефонов в игре: {len(PHONES)}  •  {VERSION}", 28, 13, (.8, .75, 1, 1)))
        grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        for title, (price, pool, color) in CASES.items():
            grid.add_widget(button(f"{title}\n{price} руб. ({len(pool)})",
                                    lambda t=title: self.open_case(t), 96, color))
        self.body.add_widget(grid)
        self.body.add_widget(button("Подработка: +2000 руб.", self.work, 60, GOLD))

    def work(self):
        self.data["money"] += 2000
        self.show(self.cases)

    def open_case(self, title):
        price, pool, _ = CASES[title]
        if not self.pay(price):
            return
        phone = dict(random.choice(pool), broken=False)
        enrich_phone(phone)
        self.data["items"].insert(0, phone)
        self.show(self.cases)
        self.roulette(phone, pool)

    def roulette(self, phone, pool):
        box = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        holder = AnchorLayout(anchor_x="center", anchor_y="center",
                              size_hint_y=None, height=dp(250))
        p3d = Phone3D(phone, show_front=False, size_hint=(None, None),
                      size=(dp(170), dp(220)))
        holder.add_widget(p3d)
        box.add_widget(holder)

        info = label("", 76, 14)
        box.add_widget(info)

        ok = button("Забрать", lambda: popup.dismiss(), 64, GOLD)
        ok.disabled = True
        box.add_widget(ok)

        popup = Popup(title=f"Открываем кейс... [{VERSION}]", title_color=GOLD, title_size=sp(17),
                      content=box, size_hint=(.94, None), height=dp(490),
                      auto_dismiss=False, separator_color=ACCENT)

        def spin(step):
            done = step >= 24
            p = phone if done else random.choice(pool)
            enrich_phone(p)
            p3d.show_front = (step % 4 == 2) and not done
            p3d.set_phone(p)
            r_name, r_color = rarity(p["value"])
            info.text = f"{r_name}\n{p['name']}\n{p['value']} руб."
            info.color = (*r_color, 1)
            if done:
                p3d.show_front = False
                p3d.set_phone(phone)
                ok.disabled = False
                popup.title = f"Ваш телефон! [{VERSION}]"
            else:
                Clock.schedule_once(lambda dt: spin(step + 1), .04 + step * step * .0008)

        popup.open()
        spin(0)

    def inventory(self):
        items = self.data["items"]
        if not items:
            self.body.add_widget(label("Пока пусто. Откройте кейс!"))
        else:
            self.body.add_widget(button("Продать все дешевле 30000", self.sell_cheap, 52, GOLD))

        pages = max(1, (len(items) + 14) // 15)
        self.page %= pages
        for p in items[self.page * 15:self.page * 15 + 15]:
            enrich_phone(p)
            card = BoxLayout(size_hint_y=None, height=dp(112), spacing=dp(6), padding=dp(4))
            anchor, _ = centered_3d(p, dp(84), dp(100))
            card.add_widget(anchor)

            info = BoxLayout(orientation="vertical", spacing=dp(2))
            info.add_widget(label(p["name"], 26, 12))
            if p.get("broken"):
                info.add_widget(label(f"СЛОМАН: {p.get('fault', 'неисправность')}", 22, 11, (1, .5, .5, 1)))
                info.add_widget(button(f"Чинить за {p.get('repair', 2000)} руб.",
                                       lambda p=p: self.repair(p), 42, PINK))
            else:
                info.add_widget(label(f"{p['value']} руб.", 22, 11, (*GOLD, 1)))
                info.add_widget(button(f"Продать за {p['value']} руб.",
                                       lambda p=p: self.sell(p), 42, tint_for(p["value"])))
            card.add_widget(info)
            self.body.add_widget(card)

        if pages > 1:
            self.body.add_widget(button(f"Дальше ({self.page + 1}/{pages})", self.next_page, 52))

    def next_page(self):
        self.page += 1
        self.show(self.inventory)

    def sell(self, phone):
        self.data["items"].remove(phone)
        self.data["money"] += phone["value"]
        self.show(self.inventory, "Продано!")

    def sell_cheap(self):
        cheap = [p for p in self.data["items"] if not p.get("broken") and p["value"] < 30000]
        for p in cheap:
            self.data["items"].remove(p)
            self.data["money"] += p["value"]
        self.show(self.inventory, f"Продано телефонов: {len(cheap)}")

    def repair(self, phone):
        cost = phone.get("repair", 2000)
        if self.pay(cost):
            phone["broken"] = False
            self.show(self.inventory, "Починен! Теперь можно продать.")

    def new_market(self):
        lots = []
        for p in random.sample(PHONES, 10):
            broken = random.random() < .5
            v = p["value"]
            lot = dict(p, broken=broken,
                       price=int(v * random.uniform(.3, .55) if broken else v * random.uniform(.8, 1.1)))
            if broken:
                lot["repair"] = int(v * random.uniform(.15, .35))
                lot["fault"] = random.choice(["разбит экран", "мёртвая батарея", "не заряжается", "треснула камера"])
            enrich_phone(lot)
            lots.append(lot)
        self.data["market"] = lots

    def market(self):
        self.body.add_widget(button("Новые объявления (200 руб.)", self.refresh, 52, GOLD))
        for lot in self.data["market"]:
            enrich_phone(lot)
            card = BoxLayout(size_hint_y=None, height=dp(130), spacing=dp(6), padding=dp(4))
            anchor, _ = centered_3d(lot, dp(84), dp(110))
            card.add_widget(anchor)

            info = BoxLayout(orientation="vertical", spacing=dp(2))
            info.add_widget(label(lot["name"], 26, 12))
            if lot.get("broken"):
                info.add_widget(label(f"{lot['fault']} • ремонт {lot.get('repair', 2000)}", 22, 11, (1, .55, .55, 1)))
                color = PINK
            else:
                info.add_widget(label(f"Рабочий • {lot['value']} руб.", 22, 11, (.6, 1, .6, 1)))
                color = BLUE
            info.add_widget(button(f"Купить за {lot['price']} руб.",
                                   lambda l=lot: self.buy(l), 40, color))
            card.add_widget(info)
            self.body.add_widget(card)

    def refresh(self):
        if self.pay(200):
            self.new_market()
            self.show(self.market)

    def buy(self, lot):
        if self.pay(lot["price"]):
            self.data["market"].remove(lot)
            self.data["items"].insert(0, lot)
            self.show(self.market, "Куплено! Смотрите во вкладке «Мои».")

    def builder(self):
        self._preview_front = getattr(self, "_preview_front", False)

        holder = AnchorLayout(anchor_x="center", anchor_y="center",
                              size_hint_y=None, height=dp(190))
        preview = Phone3D(self._current_phone(), show_front=self._preview_front,
                          size_hint=(None, None), size=(dp(140), dp(170)))
        holder.add_widget(preview)
        self._preview = preview
        self.body.add_widget(holder)

        def toggle_view():
            self._preview_front = not self._preview_front
            preview.show_front = self._preview_front
            preview.draw()
            toggle_btn.text = "Показ: спереди" if self._preview_front else "Показ: сзади"

        toggle_btn = button("Показ: спереди" if self._preview_front else "Показ: сзади",
                            toggle_view, 44, BLUE)
        self.body.add_widget(toggle_btn)

        name = TextInput(text=self.phone_name, multiline=False, size_hint_y=None,
                         height=dp(46), font_size=sp(16), background_normal="",
                         background_active="", background_color=(.14, .08, .24, 1),
                         foreground_color=(.95, .9, 1, 1), cursor_color=GOLD,
                         padding=[dp(10), dp(10), dp(10), dp(10)])
        name.bind(text=lambda i, t: setattr(self, "phone_name", t))
        self.body.add_widget(label("Название телефона", 22, 12, (.8, .75, 1, 1)))
        self.body.add_widget(name)

        self.body.add_widget(label("Камера: тап — добавить/увеличить/удалить, тянуть — двигать",
                                   36, 11, (*GOLD, 1)))
        cam_editor = CameraEditor(self.choice["Камера"], on_change=self._update_preview_and_cost)
        self.body.add_widget(cam_editor)

        size_map = {"Маленький": 0.28, "Средний": 0.36, "Большой": 0.44, "Огромный": 0.52}

        def pick_cam_shape(spinner, value):
            self.choice["Камера"]["module_shape"] = value
            self._update_preview_and_cost()

        def pick_cam_size(spinner, value):
            self.choice["Камера"]["module_size"] = size_map.get(value, 0.36)
            self._update_preview_and_cost()

        def pick_cam_pos(spinner, value):
            self.choice["Камера"]["module_pos"] = list(CAMERA_POSITIONS.get(value, [0.0, 1.0]))
            self._update_preview_and_cost()

        self.body.add_widget(label("Форма модуля камеры", 22, 12))
        sh_sp = CardSpinner(text=self.choice["Камера"]["module_shape"],
                            values=CAMERA_SHAPES, size_hint_y=None, height=dp(58))
        sh_sp.bind(text=pick_cam_shape)
        self.body.add_widget(sh_sp)

        self.body.add_widget(label("Размер модуля камеры", 22, 12))
        sz_sp = CardSpinner(text="Средний", values=list(size_map.keys()),
                            size_hint_y=None, height=dp(58))
        sz_sp.bind(text=pick_cam_size)
        self.body.add_widget(sz_sp)

        cur_pos = self.choice["Камера"].get("module_pos", [0.0, 1.0])
        cur_pos_name = "Сверху слева"
        for k, v in CAMERA_POSITIONS.items():
            if abs(v[0] - cur_pos[0]) < 0.01 and abs(v[1] - cur_pos[1]) < 0.01:
                cur_pos_name = k
                break
        self.body.add_widget(label("Расположение модуля камеры", 22, 12))
        pos_sp = CardSpinner(text=cur_pos_name, values=list(CAMERA_POSITIONS.keys()),
                             size_hint_y=None, height=dp(58))
        pos_sp.bind(text=pick_cam_pos)
        self.body.add_widget(pos_sp)

        cost_button = button("", self.assemble, 76, GOLD)
        self._cost_button = cost_button

        def pick(spinner, value, part):
            self.choice[part] = value
            self._update_preview_and_cost()

        for part, options in PARTS.items():
            self.body.add_widget(label(part, 22, 12))
            s = CardSpinner(text=self.choice[part], values=list(options),
                            size_hint_y=None, height=dp(58))
            s.bind(text=lambda i, v, part=part: pick(i, v, part))
            self.body.add_widget(s)

        self._update_preview_and_cost()
        self.body.add_widget(cost_button)

    def _current_phone(self):
        name = self.phone_name.strip() or "Мой телефон"
        cost = self._calc_total_cost()
        value = int(cost * 1.15)
        return {
            "name": name,
            "value": value,
            "Корпус": self.choice["Корпус"],
            "Подсветка": self.choice["Подсветка"],
            "Цвет огней": self.choice["Цвет огней"],
            "Фронталка": self.choice["Фронталка"],
            "camera": {
                "lenses": [list(l) for l in self.choice["Камера"]["lenses"]],
                "module_size": self.choice["Камера"]["module_size"],
                "module_shape": self.choice["Камера"]["module_shape"],
                "module_pos": list(self.choice["Камера"].get("module_pos", [0.0, 1.0])),
            },
        }

    def _calc_total_cost(self):
        total = 0
        for k, v in self.choice.items():
            if k == "Камера":
                total += camera_cost(v)
            else:
                total += PARTS[k][v]
        return total

    def _update_preview_and_cost(self):
        if hasattr(self, "_preview") and self._preview:
            self._preview.set_phone(self._current_phone())
        if hasattr(self, "_cost_button") and self._cost_button:
            self._cost_button.text = f"Собрать за {self._calc_total_cost()} руб."

    def assemble(self):
        cost = self._calc_total_cost()
        if self.pay(cost):
            value = int(cost * random.uniform(.9, 1.35))
            name = self.phone_name.strip() or "Мой телефон"
            phone = {
                "name": name,
                "value": value,
                "broken": False,
                "Корпус": self.choice["Корпус"],
                "Подсветка": self.choice["Подсветка"],
                "Цвет огней": self.choice["Цвет огней"],
                "Фронталка": self.choice["Фронталка"],
                "camera": {
                    "lenses": [list(l) for l in self.choice["Камера"]["lenses"]],
                    "module_size": self.choice["Камера"]["module_size"],
                    "module_shape": self.choice["Камера"]["module_shape"],
                    "module_pos": list(self.choice["Камера"].get("module_pos", [0.0, 1.0])),
                },
            }
            self.data["items"].insert(0, phone)
            self.show(self.builder, f"Собран «{name}»! Оценка: {value} руб.")

    # ==================== ЗАВОД ====================
    def _factory_template(self):
        mode = self.data["factory"].get("template", "Своя сборка")
        if mode == "Случайная модель":
            if self._rand_template is None:
                p = random.choice(PHONES)
                self._rand_template = {"name": p["name"], "value": p["value"]}
            return self._rand_template
        self._rand_template = None
        return self._current_phone()

    def _factory_batch_info(self):
        tmpl = self._factory_template()
        qty = int(self.data["factory"].get("qty", 3))
        unit_cost = int(tmpl["value"] * 0.65)
        total_cost = unit_cost * qty
        return tmpl, qty, unit_cost, total_cost

    def _update_factory_start_btn(self):
        if not hasattr(self, "_factory_start_btn") or not self._factory_start_btn:
            return
        tmpl, qty, unit_cost, total = self._factory_batch_info()
        if self.prod["active"]:
            self._factory_start_btn.text = "Производство уже запущено..."
            self._factory_start_btn.disabled = True
        else:
            self._factory_start_btn.disabled = False
            self._factory_start_btn.text = f"Запустить: {qty} шт. за {total} руб."
        self._factory_start_btn.paint()
        if hasattr(self, "_factory_info_lbl") and self._factory_info_lbl:
            self._factory_info_lbl.text = (
                f"Модель: {tmpl['name']}\n"
                f"Себестоимость: {unit_cost} руб./шт. • Ожидаемая цена: ~{tmpl['value']} руб."
            )

    def factory(self):
        self.body.add_widget(label("Завод по производству телефонов", 30, 16, (*GOLD, 1)))
        fdata = self.data["factory"]
        level = int(fdata.get("level", 1))
        unit_time = FACTORY_TIMES.get(level, 4.0)

        if self.prod["active"]:
            status_text = f"Работает: {self.prod['done']} / {self.prod['total']} готово"
        else:
            status_text = "Производство остановлено"
        status_lbl = label(status_text, 26, 13, (.8, .9, 1, 1))
        self.body.add_widget(status_lbl)
        self._prod_status = status_lbl

        bar = CustomProgressBar(color=GOLD, size_hint_y=None, height=dp(18))
        if self.prod["active"]:
            total_t = max(0.01, self.prod["unit_time"] * self.prod["total"])
            elapsed_total = self.prod["done"] * self.prod["unit_time"] + self.prod["elapsed"]
            bar.set_value(elapsed_total / total_t)
        else:
            bar.set_value(0)
        self.body.add_widget(bar)
        self._prod_bar = bar

        remaining_lbl = label("", 24, 12, (.75, .75, .9, 1))
        if self.prod["active"]:
            left_units = self.prod["total"] - self.prod["done"]
            left_time = left_units * self.prod["unit_time"] - self.prod["elapsed"]
            remaining_lbl.text = f"Осталось: ~{max(0, int(math.ceil(left_time)))} сек."
        else:
            remaining_lbl.text = ""
        self.body.add_widget(remaining_lbl)
        self._prod_remaining = remaining_lbl

        if self.prod["active"]:
            self.body.add_widget(button("Остановить производство (без возврата)", self.stop_production, 50, PINK))

        templates = ["Своя сборка", "Случайная модель"]
        cur_tmpl = fdata.get("template", "Своя сборка")
        if cur_tmpl not in templates:
            cur_tmpl = templates[0]

        def pick_template(sp, val):
            fdata["template"] = val
            self._rand_template = None
            self._update_factory_start_btn()

        self.body.add_widget(label("Дизайн телефона", 22, 12, (.8, .75, 1, 1)))
        tmpl_sp = CardSpinner(text=cur_tmpl, values=templates, size_hint_y=None, height=dp(56))
        tmpl_sp.bind(text=pick_template)
        self.body.add_widget(tmpl_sp)

        qty_opts = ["1", "3", "5", "10", "20"]
        cur_qty = str(fdata.get("qty", 3))
        if cur_qty not in qty_opts:
            cur_qty = "3"

        def pick_qty(sp, val):
            fdata["qty"] = int(val)
            self._update_factory_start_btn()

        self.body.add_widget(label("Размер партии", 22, 12, (.8, .75, 1, 1)))
        qty_sp = CardSpinner(text=cur_qty, values=qty_opts, size_hint_y=None, height=dp(56))
        qty_sp.bind(text=pick_qty)
        self.body.add_widget(qty_sp)

        def toggle_auto():
            fdata["auto_sell"] = not fdata.get("auto_sell", False)
            self.show(self.factory)

        auto_on = bool(fdata.get("auto_sell", False))
        self.body.add_widget(button(
            f"Автопродажа: {'ВКЛ' if auto_on else 'ВЫКЛ'}",
            toggle_auto, 50, GOLD if auto_on else CLOUD))

        info_lbl = label("", 48, 12, (.85, .85, 1, 1))
        self._factory_info_lbl = info_lbl
        self.body.add_widget(info_lbl)

        start_btn = button("", self.start_production, 64, GOLD)
        self._factory_start_btn = start_btn
        self.body.add_widget(start_btn)

        if level < 5:
            up_cost = factory_upgrade_cost(level)
            self.body.add_widget(button(
                f"Улучшить конвейер (ур. {level} → {level + 1}) за {up_cost} руб.",
                self.upgrade_factory, 56, BLUE))
        else:
            self.body.add_widget(label(f"Конвейер максимального уровня (5) • {unit_time} сек/шт.",
                                       26, 12, (.7, .9, .7, 1)))

        self.body.add_widget(label(
            f"Скорость: {unit_time} сек за телефон  •  Уровень {level}/5",
            24, 12, (.7, .7, .85, 1)))

        self.body.add_widget(label(
            "Производство продолжается при переключении вкладок.",
            22, 11, (.6, .6, .75, 1)))

        self._update_factory_start_btn()

    def start_production(self):
        if self.prod["active"]:
            return
        tmpl, qty, unit_cost, total = self._factory_batch_info()
        if not self.pay(total):
            return
        level = int(self.data["factory"].get("level", 1))
        self.prod = {
            "active": True,
            "template": copy.deepcopy(tmpl),
            "total": qty,
            "done": 0,
            "unit_time": FACTORY_TIMES.get(level, 4.0),
            "elapsed": 0.0,
            "auto_sell": bool(self.data["factory"].get("auto_sell", False)),
            "event": None,
        }
        self.prod["event"] = Clock.schedule_interval(self._factory_tick, 0.1)
        self.show(self.factory)

    def stop_production(self):
        if not self.prod["active"]:
            return
        if self.prod.get("event"):
            self.prod["event"].cancel()
        self.prod["active"] = False
        self.prod["event"] = None
        self.show(self.factory, "Производство остановлено.")

    def upgrade_factory(self):
        fdata = self.data["factory"]
        level = int(fdata.get("level", 1))
        if level >= 5:
            return
        cost = factory_upgrade_cost(level)
        if self.pay(cost):
            fdata["level"] = level + 1
            self.show(self.factory, f"Конвейер улучшен до ур. {level + 1}!")

    def _factory_tick(self, dt):
        if not self.prod["active"]:
            return
        self.prod["elapsed"] += dt
        unit_time = self.prod["unit_time"]
        while self.prod["active"] and self.prod["elapsed"] >= unit_time:
            self.prod["elapsed"] -= unit_time
            self._factory_produce_one()

        if self.prod["active"] and self.screen == self.factory:
            if hasattr(self, "_prod_bar") and self._prod_bar:
                total_t = max(0.01, unit_time * self.prod["total"])
                elapsed_total = self.prod["done"] * unit_time + self.prod["elapsed"]
                self._prod_bar.set_value(elapsed_total / total_t)
            if hasattr(self, "_prod_status") and self._prod_status:
                self._prod_status.text = f"Работает: {self.prod['done']} / {self.prod['total']} готово"
            if hasattr(self, "_prod_remaining") and self._prod_remaining:
                left_units = self.prod["total"] - self.prod["done"]
                left_time = left_units * unit_time - self.prod["elapsed"]
                self._prod_remaining.text = f"Осталось: ~{max(0, int(math.ceil(left_time)))} сек."

        self.top.text = f"Баланс: {self.data['money']} руб.  |  {VERSION}"

    def _factory_produce_one(self):
        tmpl = self.prod["template"]
        phone = copy.deepcopy(tmpl)
        phone["value"] = int(tmpl["value"] * random.uniform(0.85, 1.15))
        phone["broken"] = False
        enrich_phone(phone)
        self.prod["done"] += 1
        if self.prod["auto_sell"]:
            self.data["money"] += phone["value"]
        else:
            self.data["items"].insert(0, phone)
        if self.prod["done"] >= self.prod["total"]:
            if self.prod.get("event"):
                self.prod["event"].cancel()
            self.prod["active"] = False
            self.prod["event"] = None
            self._rand_template = None
            if self.screen == self.factory:
                self.show(self.factory, "Партия готова!")
            else:
                self.save()

if __name__ == "__main__":
    PhoneGame().run()