import json, os, datetime, calendar
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.core.window import Window

Window.clearcolor = (0.04, 0.07, 0.13, 1)
F = "ar10_kivy.json"

class ArendaApp(App):
    def build(self):
        self.db = json.load(open(F, encoding="utf-8")) if os.path.exists(F) else {"a": [{"id": i+1, "n": f"Кв {i+1}", "r": 3500, "t": 65000, "e": 5000, "s": "Свободна"} for i in range(10)], "g": []}
        self.m = datetime.date.today().strftime("%Y-%m")
        self.root = BoxLayout(orientation="vertical", padding=8, spacing=6)
        nav = BoxLayout(size_hint_y=None, height=48, spacing=4)
        for nm, fn in [("Сводка", self.d1), ("Квартиры", self.d2), ("Жильцы", self.d3)]:
            nav.add_widget(Button(text=nm, background_color=(0.23, 0.51, 0.96, 1), on_release=lambda x, f=fn: f()))
        self.root.add_widget(nav)
        self.sv_box = ScrollView()
        self.body = BoxLayout(orientation="vertical", size_hint_y=None, spacing=6)
        self.body.bind(minimum_height=self.body.setter("height"))
        self.sv_box.add_widget(self.body)
        self.root.add_widget(self.sv_box)
        self.d1()
        return self.root

    def save(self): json.dump(self.db, open(F, "w", encoding="utf-8"), ensure_ascii=False)

    def d1(self):
        self.body.clear_widgets()
        y, m = map(int, self.m.split("-")); ds = calendar.monthrange(y, m)[1]
        s0, e0 = datetime.date(y, m, 1), datetime.date(y, m, ds); tr = te = tn = 0; rows = []
        dp = sum(g["dp"] for g in self.db["g"] if g["ds"] == "Уплачен" and g["st"] != "Выехал")
        for a in self.db["a"]:
            rv = ng = 0
            for g in self.db["g"]:
                if g["aid"] == a["id"]:
                    try:
                        d1, d2 = datetime.date.fromisoformat(g["in"]), datetime.date.fromisoformat(g["out"]); n = max(1, (d2 - d1).days)
                        for i in range(n):
                            if s0 <= d1 + datetime.timedelta(days=i) <= e0: ng += 1; rv += g["tot"] / n
                    except: pass
            nt = int(rv) - a["e"]; tr += int(rv); te += a["e"]; tn += ng; rows.append((a, nt, ng))
        top = BoxLayout(size_hint_y=None, height=40, spacing=6)
        top.add_widget(Label(text=f"Месяц: {self.m}", bold=True))
        top.add_widget(Button(text="Сменить", size_hint_x=0.4, on_release=lambda x: self.ask_m()))
        self.body.add_widget(top)
        self.body.add_widget(Label(text=f"Выручка: {tr}р | Прибыль: {tr-te}р\nЗагрузка: {int(tn/(ds*10)*100)}% | Залоги: {dp}р", size_hint_y=None, height=55))
        for a, nt, ng in rows:
            ok = nt >= a["t"]; st = "ОКУПИЛАСЬ" if ok else f"-{a['t']-nt}р"
            col = (0.06, 0.72, 0.5, 1) if ok else (0.96, 0.62, 0.04, 1)
            self.body.add_widget(Button(text=f"{a['n']} [{st}]\n{ng}/{ds} дн. | Чистыми: {nt}/{a['t']}р", size_hint_y=None, height=62, background_color=col))

    def ask_m(self):
        box = BoxLayout(orientation="vertical", padding=10, spacing=8); ti = TextInput(text=self.m, multiline=False); box.add_widget(ti)
        pop = Popup(title="Год-Месяц", content=box, size_hint=(0.8, 0.35))
        box.add_widget(Button(text="ОК", on_release=lambda x: [setattr(self, "m", ti.text.strip()), pop.dismiss(), self.d1()])); pop.open()

    def d2(self):
        self.body.clear_widgets()
        for a in self.db["a"]:
            row = BoxLayout(size_hint_y=None, height=65, spacing=4)
            row.add_widget(Button(text=f"{a['n']}\nТариф:{a['r']} Окуп:{a['t']} Расх:{a['e']}", on_release=lambda x, ap=a: self.ed_a(ap)))
            col = (0.06, 0.72, 0.5, 1) if a["s"] == "Свободна" else (0.23, 0.51, 0.96, 1)
            row.add_widget(Button(text=a["s"], size_hint_x=0.38, background_color=col, on_release=lambda x, ap=a: [ap.update({"s": ["Свободна","Заселена","Уборка"][(["Свободна","Заселена","Уборка"].index(ap["s"])+1)%3]}), self.save(), self.d2()]))
            self.body.add_widget(row)

    def ed_a(self, a):
        box = BoxLayout(orientation="vertical", padding=8, spacing=6); es = {k: TextInput(text=str(a[k]), multiline=False) for k in ("n", "r", "t", "e")}
        for k in ("n", "r", "t", "e"): box.add_widget(es[k])
        pop = Popup(title="Настройка", content=box, size_hint=(0.85, 0.6))
        box.add_widget(Button(text="Сохранить", on_release=lambda x: [a.update({"n": es["n"].text or a["n"], "r": int(es["r"].text or 0), "t": int(es["t"].text or 0), "e": int(es["e"].text or 0)}), self.save(), pop.dismiss(), self.d2()])); pop.open()

    def d3(self):
        self.body.clear_widgets()
        self.body.add_widget(Button(text="+ ЗАСЕЛИТЬ / БРОНЬ", size_hint_y=None, height=50, background_color=(0.23, 0.51, 0.96, 1), on_release=lambda x: self.add_g()))
        for g in self.db["g"]:
            ap = next((x["n"] for x in self.db["a"] if x["id"] == g["aid"]), "?")
            row = BoxLayout(size_hint_y=None, height=70, spacing=4); row.add_widget(Label(text=f"{g['n']} ({ap})\n{g['in']}..{g['out']} | {g['tot']}р"))
            dc = (0.06, 0.72, 0.5, 1) if g["ds"] == "Уплачен" else (0.93, 0.26, 0.26, 1)
            row.add_widget(Button(text=f"Залог {g['dp']}р\n{g['ds']}", size_hint_x=0.35, background_color=dc, on_release=lambda x, gs=g: [gs.update({"ds": ["Не уплачен","Уплачен","Возвращён"][(["Не уплачен","Уплачен","Возвращён"].index(gs["ds"])+1)%3]}), self.save(), self.d3()]))
            row.add_widget(Button(text=g["st"], size_hint_x=0.28, on_release=lambda x, gs=g: [gs.update({"st": ["Живёт","Бронь","Выехал"][(["Живёт","Бронь","Выехал"].index(gs["st"])+1)%3]}), self.save(), self.d3()]))
            self.body.add_widget(row)

    def add_g(self):
        box = BoxLayout(orientation="vertical", padding=8, spacing=4)
        flds = [("aid", "1"), ("n", "Гость"), ("in", f"{self.m}-01"), ("out", f"{self.m}-03"), ("tot", "7000"), ("dp", "3000")]
        es = {k: TextInput(text=d, multiline=False) for k, d in flds}
        for k, _ in flds: box.add_widget(es[k])
        pop = Popup(title="Кв(1-10), Имя, Заезд, Выезд, Сумма, Залог", content=box, size_hint=(0.9, 0.75))
        def sv(x):
            aid = max(1, min(10, int(es["aid"].text or 1)))
            self.db["g"].insert(0, {"aid": aid, "n": es["n"].text, "in": es["in"].text, "out": es["out"].text, "tot": int(es["tot"].text or 0), "dp": int(es["dp"].text or 0), "ds": "Не уплачен", "st": "Живёт"})
            for a in self.db["a"]:
                if a["id"] == aid: a["s"] = "Заселена"
            self.save(); pop.dismiss(); self.d3()
        box.add_widget(Button(text="Заселить", on_release=sv)); pop.open()

ArendaApp().run()
