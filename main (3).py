import json, math, os, random
from kivy.animation import Animation
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Rectangle, RoundedRectangle, Ellipse, Line
from kivy.metrics import dp, sp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner, SpinnerOption
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget

CLOUD = (.55, .30, .95)
BLUE = (.25, .65, 1)
PINK = (1, .30, .65)
GOLD = (1, .78, .20)
BG = (.05, .03, .10, 1)
CARD = (.20, .10, .34, 1)
ACCENT = (.55, .25, .95, 1)

# бренд: модель=цена в тысячах рублей (для самой младшей памяти)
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

PARTS = {
 "Корпус": {"Фиолетовый пластик": 1000, "Чёрное стекло": 3000, "Белое стекло": 3000, "Титан": 9000, "Розовое стекло": 3000, "Синий алюминий": 4000, "Зелёная кожа": 5000, "Дерево": 6000, "Золото": 30000, "Карбон": 8000},
 "Экран": {"IPS 90 Гц": 3000, "AMOLED 120 Гц": 8000, "LTPO 144 Гц": 15000},
 "Процессор": {"Unisoc SC9863A": 800, "Unisoc T606": 1200, "Unisoc T612": 1400, "Unisoc T616": 1600, "Unisoc T619": 1900, "Unisoc T760": 3500, "Unisoc T820": 5000, "Helio G36": 1000, "Helio G85": 1800, "Helio G99": 3000, "Dimensity 6100+": 3500, "Dimensity 7300": 6000, "Dimensity 8300": 10000, "Dimensity 8400": 13000, "Dimensity 9300": 20000, "Dimensity 9400": 25000, "Dimensity 9500": 30000, "Snapdragon 4 Gen 2": 3000, "Snapdragon 6 Gen 3": 5500, "Snapdragon 7 Gen 3": 9000, "Snapdragon 7+ Gen 3": 12000, "Snapdragon 8s Gen 3": 16000, "Snapdragon 8 Gen 2": 17000, "Snapdragon 8 Gen 3": 21000, "Snapdragon 8 Elite": 27000, "Snapdragon 8 Elite Gen 5": 33000, "Exynos 1380": 5500, "Exynos 1580": 8000, "Exynos 2400": 18000, "Exynos 2500": 23000, "Apple A15": 14000, "Apple A16": 18000, "Apple A17 Pro": 24000, "Apple A18": 26000, "Apple A18 Pro": 30000, "Apple A19 Pro": 36000, "Tensor G3": 14000, "Tensor G4": 18000, "Tensor G5": 24000, "Kirin 8000": 9000, "Kirin 9010": 20000, "Kirin 9020": 26000, "Xiaomi XRING O1": 28000},
 "Камера": {"13 Мп": 1500, "50 Мп тройная": 9000, "200 Мп перископ": 20000},
 "Батарея": {"4000 мАч": 1000, "5500 мАч": 2500, "7000 мАч": 4500},
 "Память": {"128 ГБ": 2000, "512 ГБ": 7000, "1 ТБ": 13000},
 "Подсветка": {"Нет": 0, "Кольцо": 2000, "Полоски": 3500, "Глифы": 6000, "Рамка": 4000, "Точки": 3000, "Сердце": 4500},
 "Цвет огней": {"Белый": 0, "Фиолетовый": 500, "Голубой": 500, "Красный": 500, "Зелёный": 500, "Жёлтый": 500, "Розовый": 500, "Оранжевый": 500},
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
BODY = {"Фиолетовый пластик": (.45, .2, .75), "Чёрное стекло": (.05, .05, .07),
        "Белое стекло": (.88, .88, .92), "Титан": (.5, .48, .45),
        "Розовое стекло": (.95, .6, .75), "Синий алюминий": (.2, .35, .75), "Зелёная кожа": (.15, .4, .28),
        "Дерево": (.55, .34, .18), "Золото": (.85, .68, .3), "Карбон": (.16, .16, .18)}
LIGHT = {"Белый": (1, 1, 1), "Фиолетовый": (.75, .35, 1), "Голубой": (.2, .9, 1), "Красный": (1, .2, .25),
         "Зелёный": (.3, 1, .4), "Жёлтый": (1, .9, .2), "Розовый": (1, .4, .75), "Оранжевый": (1, .55, .1)}

RARITY = ((15000, "Обычный", (.60, .60, .68)), (35000, "Редкий", BLUE), (70000, "Эпический", (.70, .35, 1)),
          (100000, "Мифический", PINK), (10**9, "Легендарный", GOLD))

def rarity(value):
    return next((name, color) for limit, name, color in RARITY if value < limit)

def tint_for(value):
    return rarity(value)[1]

class Card:
    """Тёмная карточка с цветной неоновой рамкой."""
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
            Color(*self.tint, .45 if down else .16)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(14)])
            Color(*self.tint, 1)
            Line(rounded_rectangle=(self.x + 1, self.y + 1, self.width - 2, self.height - 2, dp(14)), width=dp(1.2))

class CardButton(Card, Button):
    def __init__(self, tint=CLOUD, **kw):
        super().__init__(**kw)
        self.tint = tint
        self.setup()

class CardOption(Card, SpinnerOption):
    def __init__(self, **kw):
        super().__init__(**kw)
        self.height = dp(52)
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

def label(text, h=32, size=15):
    w = Label(text=text, size_hint_y=None, height=dp(h), font_size=sp(size), bold=True,
              halign="center", valign="middle")
    w.bind(size=lambda i, s: setattr(i, "text_size", s))
    return w

def button(text, action, h=70, tint=CLOUD):
    b = CardButton(tint=tint, text=text, size_hint_y=None, height=dp(h), font_size=sp(14))
    b.bind(on_release=lambda i: action())
    return b

def tint_for(value):
    return GOLD if value >= 70000 else PINK if value >= 30000 else BLUE

class Preview(Widget):
    def __init__(self, choice, **kw):
        super().__init__(size_hint_y=None, height=dp(260), **kw)
        self.choice = choice
        self.bind(pos=self.draw, size=self.draw)

    def draw(self, *args):
        c = self.choice
        x, y, w, h = self.center_x - dp(62), self.y + dp(5), dp(124), dp(250)
        self.canvas.clear()
        with self.canvas:
            Color(*BODY[c["Корпус"]])
            RoundedRectangle(pos=(x, y), size=(w, h), radius=[dp(22)])
            Color(.35, .35, .4)
            RoundedRectangle(pos=(x + dp(10), y + h - dp(78)), size=(dp(58), dp(68)), radius=[dp(14)])
            lenses = {"13 Мп": 1, "50 Мп тройная": 3, "200 Мп перископ": 4}[c["Камера"]]
            Color(.02, .02, .05)
            for i in range(lenses):
                Ellipse(pos=(x + dp(14 + 27 * (i % 2)), y + h - dp(40 + 29 * (i // 2))), size=(dp(23), dp(23)))
            Color(*LIGHT[c["Цвет огней"]])
            kind, cx = c["Подсветка"], x + w / 2
            if kind == "Кольцо":
                Line(circle=(cx, y + h * .42, dp(36)), width=dp(3))
            elif kind == "Полоски":
                for i in range(3):
                    Line(points=[x + dp(25), y + dp(60 + i * 30), x + w - dp(25), y + dp(75 + i * 30)], width=dp(3))
            elif kind == "Рамка":
                Line(rounded_rectangle=(x + dp(5), y + dp(5), w - dp(10), h - dp(10), dp(18)), width=dp(2))
            elif kind == "Точки":
                for i in range(20):
                    Ellipse(pos=(x + dp(26 + 20 * (i % 4)), y + dp(40 + 20 * (i // 4))), size=(dp(8), dp(8)))
            elif kind == "Сердце":
                pts = []
                for i in range(41):
                    t = i * math.pi / 20
                    pts += [cx + dp(2.4) * 16 * math.sin(t) ** 3,
                            y + h * .4 + dp(2.4) * (13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))]
                Line(points=pts, width=dp(2.5))
            elif kind == "Глифы":
                Line(circle=(cx, y + h * .45, dp(38), 30, 320), width=dp(3))
                Line(points=[x + w - dp(38), y + h - dp(20), x + w - dp(15), y + h - dp(55)], width=dp(3))
                Line(points=[cx, y + dp(25), cx, y + dp(60)], width=dp(3))
                Ellipse(pos=(cx - dp(4), y + dp(10)), size=(dp(8), dp(8)))

class PhoneGame(App):
    def build(self):
        Window.clearcolor = BG
        self.path = os.path.join(self.user_data_dir, "save.json")
        try:
            with open(self.path, encoding="utf-8") as f:
                self.data = json.load(f)
        except (OSError, ValueError):
            self.data = {"money": 100000, "items": [], "market": []}
        if not self.data["market"]:
            self.new_market()
        self.choice = {k: next(iter(v)) for k, v in PARTS.items()}
        self.phone_name = "Мой телефон"
        self.page = 0
        root = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(6))
        self.top = button("", lambda: None, 72, PINK)
        self.top.font_size = sp(20)
        root.add_widget(self.top)
        scroll = ScrollView()
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=dp(6))
        self.body.bind(minimum_height=self.body.setter("height"))
        scroll.add_widget(self.body)
        root.add_widget(scroll)
        nav = BoxLayout(size_hint_y=None, height=dp(66), spacing=dp(3))
        self.tabs = {}
        for title, screen in (("Кейсы", self.cases), ("Мои", self.inventory), ("Авито", self.market), ("Сборка", self.builder)):
            tab = button(title, lambda s=screen: self.show(s), 64)
            self.tabs[screen.__name__] = tab
            nav.add_widget(tab)
        root.add_widget(nav)
        self.show(self.cases)
        return root

    def show(self, screen, message=""):
        self.screen = screen
        self.body.clear_widgets()
        self.top.text = f"Баланс: {self.data['money']} руб."
        if message:
            self.body.add_widget(label(message, 70))
        screen()
        for key, tab in self.tabs.items():
            tab.tint = GOLD if key == screen.__name__ else CLOUD
            tab.paint()
        self.body.opacity = 0
        Animation(opacity=1, duration=.25).start(self.body)
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False)

    def pay(self, cost):
        if self.data["money"] < cost:
            self.show(self.screen, "Не хватает денег!")
            return False
        self.data["money"] -= cost
        return True

    def cases(self):
        self.body.add_widget(label(f"Телефонов в игре: {len(PHONES)}"))
        grid = GridLayout(cols=2, spacing=dp(8), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        for title, (price, _, color) in CASES.items():
            grid.add_widget(button(f"{title}\n{price} руб.", lambda t=title: self.open_case(t), 100, color))
        self.body.add_widget(grid)
        self.body.add_widget(button("Подработка: +2000 руб.", self.work))

    def work(self):
        self.data["money"] += 2000
        self.show(self.cases)

    def open_case(self, title):
        price, pool, _ = CASES[title]
        if not self.pay(price):
            return
        phone = dict(random.choice(pool), broken=False)
        self.data["items"].insert(0, phone)
        self.show(self.cases)
        self.roulette(phone, pool)

    def roulette(self, phone, pool):
        box = BoxLayout(orientation="vertical", padding=dp(8), spacing=dp(10))
        card = button("", lambda: None, 180, BLUE)
        card.font_size = sp(19)
        ok = button("Забрать", lambda: popup.dismiss(), 80)
        ok.disabled = True
        box.add_widget(card)
        box.add_widget(ok)
        popup = Popup(title="Открываем кейс...", content=box, size_hint=(.94, None), height=dp(360),
                      auto_dismiss=False, separator_color=ACCENT)
        def spin(step):
            done = step >= 22
            p = phone if done else random.choice(pool)
            card.text = rarity(p["value"])[0] + "\n" + p["name"] + (f"\n{p['value']} руб." if done else "")
            card.tint = tint_for(p["value"])
            card.paint()
            if done:
                ok.disabled = False
                popup.title = "Ваш телефон!"
            else:
                Clock.schedule_once(lambda dt: spin(step + 1), .04 + step * step * .0006)
        popup.open()
        spin(0)

    def inventory(self):
        items = self.data["items"]
        if not items:
            self.body.add_widget(label("Пока пусто. Откройте кейс!"))
        else:
            self.body.add_widget(button("Продать все дешевле 30000", self.sell_cheap, 56, GOLD))
        pages = max(1, (len(items) + 14) // 15)
        self.page %= pages
        for p in items[self.page * 15:self.page * 15 + 15]:
            if p["broken"]:
                self.body.add_widget(button(f"{p['name']} (СЛОМАН)\nЧинить за {p['repair']} руб.", lambda p=p: self.repair(p), 100, PINK))
            else:
                self.body.add_widget(button(f"{p['name']}\nПродать за {p['value']} руб.", lambda p=p: self.sell(p), 100, tint_for(p["value"])))
        if pages > 1:
            self.body.add_widget(button(f"Дальше ({self.page + 1}/{pages})", self.next_page))

    def next_page(self):
        self.page += 1
        self.show(self.inventory)

    def sell(self, phone):
        self.data["items"].remove(phone)
        self.data["money"] += phone["value"]
        self.show(self.inventory, "Продано!")

    def sell_cheap(self):
        cheap = [p for p in self.data["items"] if not p["broken"] and p["value"] < 30000]
        for p in cheap:
            self.data["items"].remove(p)
            self.data["money"] += p["value"]
        self.show(self.inventory, f"Продано телефонов: {len(cheap)}")

    def repair(self, phone):
        if self.pay(phone["repair"]):
            phone["broken"] = False
            self.show(self.inventory, "Починен! Теперь можно продать.")

    def new_market(self):
        lots = []
        for p in random.sample(PHONES, 10):
            broken = random.random() < .5
            v = p["value"]
            lot = dict(p, broken=broken, price=int(v * random.uniform(.3, .55) if broken else v * random.uniform(.8, 1.1)))
            if broken:
                lot["repair"] = int(v * random.uniform(.15, .35))
                lot["fault"] = random.choice(["разбит экран", "мёртвая батарея", "не заряжается", "треснула камера"])
            lots.append(lot)
        self.data["market"] = lots

    def market(self):
        self.body.add_widget(button("Новые объявления (200 руб.)", self.refresh))
        for lot in self.data["market"]:
            state = f"{lot['fault']}, ремонт {lot['repair']}" if lot["broken"] else "рабочий"
            text = f"{lot['name']}\n{state}\nКупить за {lot['price']} (после продажи: {lot['value']})"
            self.body.add_widget(button(text, lambda l=lot: self.buy(l), 130, PINK if lot["broken"] else BLUE))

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
        preview = Preview(self.choice)
        cost_button = button("", self.assemble, 80, GOLD)
        def update():
            cost_button.text = f"Собрать за {sum(PARTS[k][v] for k, v in self.choice.items())} руб."
        def pick(spinner, value, part):
            self.choice[part] = value
            preview.draw()
            update()
        name = TextInput(text=self.phone_name, multiline=False, size_hint_y=None, height=dp(48), font_size=sp(17),
                         background_normal="", background_color=(.94, .9, 1, 1), foreground_color=(.15, .05, .3, 1))
        name.bind(text=lambda i, t: setattr(self, "phone_name", t))
        self.body.add_widget(preview)
        self.body.add_widget(name)
        for part, options in PARTS.items():
            s = CardSpinner(text=self.choice[part], values=list(options), size_hint_y=None, height=dp(64))
            s.bind(text=lambda i, v, part=part: pick(i, v, part))
            self.body.add_widget(label(part, 24, 13))
            self.body.add_widget(s)
        update()
        self.body.add_widget(cost_button)

    def assemble(self):
        cost = sum(PARTS[k][v] for k, v in self.choice.items())
        if self.pay(cost):
            value = int(cost * random.uniform(.9, 1.35))
            name = self.phone_name.strip() or "Мой телефон"
            self.data["items"].insert(0, {"name": name, "value": value, "broken": False})
            self.show(self.builder, f"Собран «{name}»! Покупатели дают {value} руб.")

if __name__ == "__main__":
    PhoneGame().run()
