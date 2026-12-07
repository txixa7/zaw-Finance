# -*- coding: utf-8 -*-
# ZAW Finance v1.3 - Pydroid 3 + Kivy + SQLite + Backup/Restore
# Optional Myanmar font: put Pyidaungsu.ttf beside this file.

import os
import ast
import operator
import sqlite3
from datetime import date
from kivy.app import App
from kivy.metrics import dp, sp
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.graphics import Color, RoundedRectangle

# ---------- Theme ----------
GREEN = (0.015, 0.24, 0.12, 1)
DARK_GREEN = (0.008, 0.10, 0.055, 1)
GOLD = (0.90, 0.68, 0.18, 1)
LIGHT_GOLD = (1.0, 0.84, 0.40, 1)
WHITE = (0.96, 0.97, 0.94, 1)
MUTED = (0.72, 0.78, 0.73, 1)
RED = (0.72, 0.12, 0.12, 1)
BLUE = (0.08, 0.25, 0.52, 1)

FONT_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "Pyidaungsu.ttf")
FONT = FONT_FILE if os.path.exists(FONT_FILE) else None

Window.clearcolor = DARK_GREEN


def font_args():
    return {"font_name": FONT} if FONT else {}


def make_label(text, size=16, color=WHITE, height=None, halign="left"):
    kwargs = font_args()
    lbl = Label(text=str(text), font_size=sp(size), color=color,
                halign=halign, valign="middle", **kwargs)
    if height:
        lbl.size_hint_y = None
        lbl.height = dp(height)
    lbl.bind(size=lambda obj, value: setattr(obj, "text_size", (value[0], None)))
    return lbl


def make_button(text, callback, color=GREEN, height=48, text_color=WHITE):
    btn = Button(text=text, size_hint_y=None, height=dp(height),
                 background_normal="", background_down="",
                 background_color=color, color=text_color,
                 font_size=sp(16), **font_args())
    btn.bind(on_release=lambda *_: callback())
    return btn


def make_input(hint, text="", input_filter=None):
    box = TextInput(text=str(text), hint_text=hint, multiline=False,
                    size_hint_y=None, height=dp(46), padding=(dp(12), dp(12)),
                    background_normal="", background_active="",
                    background_color=(0.08, 0.15, 0.11, 1),
                    foreground_color=WHITE, hint_text_color=MUTED,
                    cursor_color=GOLD, font_size=sp(16),
                    input_filter=input_filter, **font_args())
    return box


def money_text(value):
    """Show whole kyat without unnecessary .00; keep real decimals when present."""
    value = float(value)
    if value.is_integer():
        return "{:,.0f}".format(value)
    return "{:,.2f}".format(value).rstrip("0").rstrip(".")


class ZawFinanceApp(App):
    title = "ZAW Finance"

    def build(self):
        self.db_path = os.path.join(self.user_data_dir, "zaw_finance.db")
        self.db = sqlite3.connect(self.db_path)
        self.db.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            amount REAL NOT NULL,
            date TEXT NOT NULL,
            note TEXT
        )""")
        self.db.execute("""CREATE TABLE IF NOT EXISTS debts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL,
            person TEXT NOT NULL,
            amount REAL NOT NULL,
            paid REAL NOT NULL DEFAULT 0,
            date TEXT NOT NULL,
            note TEXT
        )""")
        self.db.commit()

        # Android hardware Back: return to Home from inner pages.
        Window.bind(on_keyboard=self.on_keyboard)

        self.sm = ScreenManager()
        self.home = Screen(name="home")
        self.sm.add_widget(self.home)
        self.build_home()

        for name, title in [
            ("income", "ဝင်ငွေစာရင်း"),
            ("expense", "ထွက်ငွေစာရင်း"),
            ("debt", "အကြွေးစာရင်း"),
            ("month", "လချုပ်"),
            ("year", "နှစ်ချုပ်"),
            ("calculator", "Calculator"),
            ("settings", "ဆက်တင်")
        ]:
            screen = Screen(name=name)
            self.sm.add_widget(screen)
            if name in ("income", "expense"):
                self.build_transaction_screen(screen, name, title)
            elif name == "debt":
                self.build_debt_screen(screen)
            elif name == "month":
                self.build_summary_screen(screen, "month")
            elif name == "year":
                self.build_summary_screen(screen, "year")
            elif name == "calculator":
                self.build_calculator_screen(screen)
            else:
                self.build_settings_screen(screen)

        return self.sm

    def on_keyboard(self, window, key, scancode, codepoint, modifiers):
        # Android Back / Escape: inner page -> Home; Home -> let Android close app.
        if key == 27:
            if self.sm.current != "home":
                self.go("home")
                return True
            return False
        return False

    def page(self, screen, title):
        outer = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(9))
        header = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        header.add_widget(make_label(title, 20, LIGHT_GOLD, halign="center"))
        outer.add_widget(header)
        screen.add_widget(outer)
        return outer

    def add_scroll(self, parent):
        scroll = ScrollView()
        content = BoxLayout(orientation="vertical", spacing=dp(8),
                            size_hint_y=None, padding=(0, dp(4)))
        content.bind(minimum_height=content.setter("height"))
        scroll.add_widget(content)
        parent.add_widget(scroll)
        return content

    def build_home(self):
        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))
        self.home.add_widget(root)
        root.add_widget(make_label("👑 ZAW Finance", 30, GOLD, 62, "center"))
        root.add_widget(make_label("Manage Your Money Better", 13, LIGHT_GOLD, 28, "center"))
        root.add_widget(make_label("ကိုယ့်ငွေကြေးကို စနစ်တကျ စီမံခန့်ခွဲပါ", 15, WHITE, 36, "center"))

        grid = GridLayout(cols=2, spacing=dp(10), size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        menus = [
            ("💰  ဝင်ငွေစာရင်း", "income", GREEN),
            ("👛  ထွက်ငွေစာရင်း", "expense", (0.38, 0.08, 0.08, 1)),
            ("🧮  Calculator", "calculator", BLUE),
            ("🤝  အကြွေးစာရင်း", "debt", (0.20, 0.12, 0.34, 1)),
            ("📊  နှစ်ချုပ်", "year", (0.02, 0.30, 0.25, 1)),
            ("📅  လချုပ်", "month", (0.42, 0.27, 0.04, 1)),
        ]
        for text, target, color in menus:
            grid.add_widget(make_button(text, lambda t=target: self.go(t),
                                        color=color, height=82, text_color=LIGHT_GOLD))
        root.add_widget(grid)
        root.add_widget(make_button("⚙  ဆက်တင်", lambda: self.go("settings"),
                                    color=(0.16, 0.20, 0.17, 1), height=54,
                                    text_color=LIGHT_GOLD))
        root.add_widget(make_label("ZAW Finance v1.2  •  Gold & Emerald", 12, MUTED, 28, "center"))

    def go(self, name):
        self.sm.current = name
        if name in ("income", "expense"):
            self.refresh_transactions(name)
        elif name == "debt":
            self.refresh_debts()
        elif name in ("month", "year"):
            self.refresh_summary(name)

    # ---------- Income / Expense ----------
    def build_transaction_screen(self, screen, kind, title):
        root = self.page(screen, title)
        content = self.add_scroll(root)
        self.tx_kind = kind
        # Keep independent form widgets for each screen.
        amount = make_input("ပမာဏ (ဥပမာ 50000)", input_filter="float")
        dt = make_input("ရက်စွဲ YYYY-MM-DD", date.today().isoformat())
        note = make_input("မှတ်ချက် (ဘယ်ကဝင် / ဘာအတွက်သုံး)")
        setattr(screen, "amount_input", amount)
        setattr(screen, "date_input", dt)
        setattr(screen, "note_input", note)
        setattr(screen, "edit_id", None)

        content.add_widget(make_label("ပမာဏ (Ks) *", 15, LIGHT_GOLD, 28))
        content.add_widget(amount)
        content.add_widget(make_label("ရက်စွဲ *", 15, LIGHT_GOLD, 28))
        content.add_widget(dt)
        content.add_widget(make_label("မှတ်ချက်", 15, LIGHT_GOLD, 28))
        content.add_widget(note)

        def save():
            self.save_transaction(screen, kind)

        def clear():
            screen.amount_input.text = ""
            screen.date_input.text = date.today().isoformat()
            screen.note_input.text = ""
            screen.edit_id = None
            screen.save_btn.text = "သိမ်းဆည်းမယ်"

        screen.save_btn = make_button("သိမ်းဆည်းမယ်", save, color=GREEN if kind == "income" else RED)
        content.add_widget(screen.save_btn)
        content.add_widget(make_button("အသစ်ပြန်ရေးမယ်", clear, color=(0.20, 0.22, 0.20, 1)))
        content.add_widget(make_label("စာရင်းမှတ်တမ်း", 18, LIGHT_GOLD, 36))
        screen.records_box = BoxLayout(orientation="vertical", spacing=dp(7), size_hint_y=None)
        screen.records_box.bind(minimum_height=screen.records_box.setter("height"))
        content.add_widget(screen.records_box)

    def save_transaction(self, screen, kind):
        try:
            amount = float(screen.amount_input.text.replace(",", "").strip())
            if amount <= 0:
                raise ValueError
            dt = screen.date_input.text.strip()
            date.fromisoformat(dt)
            note = screen.note_input.text.strip()
        except Exception:
            self.message("ပမာဏနဲ့ ရက်စွဲကို မှန်ကန်စွာ ဖြည့်ပါ။ ရက်စွဲကို YYYY-MM-DD ပုံစံရေးပါ။")
            return

        if screen.edit_id is None:
            self.db.execute("INSERT INTO transactions(kind,amount,date,note) VALUES(?,?,?,?)",
                            (kind, amount, dt, note))
        else:
            self.db.execute("UPDATE transactions SET amount=?,date=?,note=? WHERE id=? AND kind=?",
                            (amount, dt, note, screen.edit_id, kind))
        self.db.commit()
        screen.amount_input.text = ""
        screen.date_input.text = date.today().isoformat()
        screen.note_input.text = ""
        screen.edit_id = None
        screen.save_btn.text = "သိမ်းဆည်းမယ်"
        self.refresh_transactions(kind)
        self.message("စာရင်း သိမ်းဆည်းပြီးပါပြီ။")

    def refresh_transactions(self, kind):
        screen = self.sm.get_screen(kind)
        box = screen.records_box
        box.clear_widgets()
        rows = self.db.execute(
            "SELECT id,amount,date,note FROM transactions WHERE kind=? ORDER BY date DESC,id DESC",
            (kind,)).fetchall()
        total = sum(r[1] for r in rows)
        color = GREEN if kind == "income" else RED
        box.add_widget(make_label("စုစုပေါင်း: {} Ks".format(money_text(total)), 17, LIGHT_GOLD, 36))
        if not rows:
            box.add_widget(make_label("စာရင်းမရှိသေးပါ။", 14, MUTED, 36))
        for rid, amount, dt, note in rows:
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(100),
                             padding=dp(7), spacing=dp(4))
            card.add_widget(make_label("{} Ks   |   {}".format(money_text(amount), dt), 15, LIGHT_GOLD, 28))
            card.add_widget(make_label(note or "မှတ်ချက်မရှိ", 13, WHITE, 25))
            actions = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(6))
            actions.add_widget(make_button("ပြင်ဆင်မယ်", lambda r=rid, k=kind: self.edit_transaction(k, r),
                                           color=BLUE, height=32))
            actions.add_widget(make_button("ဖျက်မယ်", lambda r=rid, k=kind: self.delete_transaction(k, r),
                                           color=RED, height=32))
            card.add_widget(actions)
            box.add_widget(card)

    def edit_transaction(self, kind, rid):
        screen = self.sm.get_screen(kind)
        row = self.db.execute("SELECT amount,date,note FROM transactions WHERE id=?", (rid,)).fetchone()
        if row:
            screen.amount_input.text = str(row[0])
            screen.date_input.text = row[1]
            screen.note_input.text = row[2] or ""
            screen.edit_id = rid
            screen.save_btn.text = "ပြင်ဆင်ပြီး သိမ်းမယ်"

    def delete_transaction(self, kind, rid):
        self.db.execute("DELETE FROM transactions WHERE id=?", (rid,))
        self.db.commit()
        self.refresh_transactions(kind)

    # ---------- Debts ----------
    def build_debt_screen(self, screen):
        root = self.page(screen, "အကြွေးစာရင်း")
        content = self.add_scroll(root)
        screen.person = make_input("လူအမည် / ဆိုင်အမည်")
        screen.kind = make_input("အမျိုးအစား: ရရန် သို့မဟုတ် ပေးရန်")
        screen.amount = make_input("အကြွေးစုစုပေါင်း (Ks)", input_filter="float")
        screen.paid = make_input("ဆပ်ပြီးငွေ (မရှိလျှင် 0)", "0", input_filter="float")
        screen.dt = make_input("ရက်စွဲ YYYY-MM-DD", date.today().isoformat())
        screen.note = make_input("မှတ်ချက်")
        for label, widget in [
            ("အမည်", screen.person), ("အမျိုးအစား (ရရန် / ပေးရန်)", screen.kind),
            ("အကြွေးပမာဏ", screen.amount), ("ဆပ်ပြီးငွေ", screen.paid),
            ("ရက်စွဲ", screen.dt), ("မှတ်ချက်", screen.note)
        ]:
            content.add_widget(make_label(label, 14, LIGHT_GOLD, 25))
            content.add_widget(widget)
        content.add_widget(make_button("အကြွေးသိမ်းမယ်", lambda: self.save_debt(), color=GREEN))
        content.add_widget(make_label("အကြွေးမှတ်တမ်း", 18, LIGHT_GOLD, 36))
        screen.records = BoxLayout(orientation="vertical", spacing=dp(7), size_hint_y=None)
        screen.records.bind(minimum_height=screen.records.setter("height"))
        content.add_widget(screen.records)

    def save_debt(self):
        s = self.sm.get_screen("debt")
        try:
            person = s.person.text.strip()
            kind = s.kind.text.strip()
            amount = float(s.amount.text)
            paid = float(s.paid.text or "0")
            dt = s.dt.text.strip()
            date.fromisoformat(dt)
            if not person or kind not in ("ရရန်", "ပေးရန်") or amount <= 0 or paid < 0 or paid > amount:
                raise ValueError
        except Exception:
            self.message("အမည်၊ အမျိုးအစား (ရရန်/ပေးရန်)၊ ပမာဏနဲ့ ရက်စွဲကို စစ်ဆေးပါ။")
            return
        self.db.execute("INSERT INTO debts(kind,person,amount,paid,date,note) VALUES(?,?,?,?,?,?)",
                        (kind, person, amount, paid, dt, s.note.text.strip()))
        self.db.commit()
        for w in (s.person, s.kind, s.amount, s.paid, s.note):
            w.text = ""
        s.paid.text = "0"
        s.dt.text = date.today().isoformat()
        self.refresh_debts()
        self.message("အကြွေးစာရင်း သိမ်းပြီးပါပြီ။")

    def refresh_debts(self):
        s = self.sm.get_screen("debt")
        s.records.clear_widgets()
        rows = self.db.execute("SELECT id,kind,person,amount,paid,date,note FROM debts ORDER BY date DESC,id DESC").fetchall()
        for rid, kind, person, amount, paid, dt, note in rows:
            remain = amount - paid
            card = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(112), spacing=dp(3))
            card.add_widget(make_label("{} | {} | {}".format(kind, person, dt), 14, LIGHT_GOLD, 25))
            card.add_widget(make_label("စုစုပေါင်း {} Ks | ကျန် {} Ks".format(money_text(amount), money_text(remain)), 13, WHITE, 25))
            card.add_widget(make_label(note or "မှတ်ချက်မရှိ", 12, MUTED, 22))
            actions = BoxLayout(size_hint_y=None, height=dp(32), spacing=dp(5))
            actions.add_widget(make_button("အပြည့်ဆပ်ပြီး", lambda r=rid: self.mark_debt_paid(r),
                                           color=GREEN, height=30))
            actions.add_widget(make_button("ဖျက်မယ်", lambda r=rid: self.delete_debt(r),
                                           color=RED, height=30))
            card.add_widget(actions)
            s.records.add_widget(card)
        if not rows:
            s.records.add_widget(make_label("အကြွေးစာရင်း မရှိသေးပါ။", 14, MUTED, 35))

    def mark_debt_paid(self, rid):
        self.db.execute("UPDATE debts SET paid=amount WHERE id=?", (rid,))
        self.db.commit()
        self.refresh_debts()

    def delete_debt(self, rid):
        self.db.execute("DELETE FROM debts WHERE id=?", (rid,))
        self.db.commit()
        self.refresh_debts()

    # ---------- Monthly / Yearly summaries ----------
    def build_summary_screen(self, screen, mode):
        title = "လချုပ်" if mode == "month" else "နှစ်ချုပ်"
        root = self.page(screen, title)
        content = self.add_scroll(root)
        screen.selector = make_input("YYYY-MM" if mode == "month" else "YYYY",
                                     date.today().strftime("%Y-%m" if mode == "month" else "%Y"))
        content.add_widget(make_label("လ / နှစ် ရွေးပါ", 14, LIGHT_GOLD, 28))
        content.add_widget(screen.selector)
        content.add_widget(make_button("စာရင်းကြည့်မယ်", lambda: self.refresh_summary(mode), color=GREEN))
        screen.result = BoxLayout(orientation="vertical", spacing=dp(8), size_hint_y=None)
        screen.result.bind(minimum_height=screen.result.setter("height"))
        content.add_widget(screen.result)

    def refresh_summary(self, mode):
        s = self.sm.get_screen(mode)
        s.result.clear_widgets()
        key = s.selector.text.strip()
        if mode == "month":
            try:
                if len(key) != 7 or key[4] != "-":
                    raise ValueError
                int(key[:4]); m = int(key[5:7])
                if not 1 <= m <= 12: raise ValueError
            except Exception:
                s.result.add_widget(make_label("လကို YYYY-MM ပုံစံရေးပါ။ ဥပမာ 2026-12", 14, RED, 36))
                return
            condition, param = "substr(date,1,7)=?", key
        else:
            if len(key) != 4 or not key.isdigit():
                s.result.add_widget(make_label("နှစ်ကို YYYY ပုံစံရေးပါ။ ဥပမာ 2026", 14, RED, 36))
                return
            condition, param = "substr(date,1,4)=?", key

        income = self.db.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='income' AND " + condition,
            (param,)).fetchone()[0]
        expense = self.db.execute(
            "SELECT COALESCE(SUM(amount),0) FROM transactions WHERE kind='expense' AND " + condition,
            (param,)).fetchone()[0]
        balance = income - expense
        s.result.add_widget(make_label(("လစဉ်" if mode == "month" else "နှစ်အလိုက်") + " ဝင်ငွေ: {} Ks".format(money_text(income)), 17, LIGHT_GOLD, 42))
        s.result.add_widget(make_label("စုစုပေါင်း ထွက်ငွေ: {} Ks".format(money_text(expense)), 17, WHITE, 42))
        s.result.add_widget(make_label("ဝင်ငွေ - ထွက်ငွေ = {} Ks".format(money_text(balance)), 17, LIGHT_GOLD, 42))
        s.result.add_widget(make_label("ဝင်ငွေစာရင်း", 16, LIGHT_GOLD, 32))
        rows = self.db.execute(
            "SELECT date,amount,note FROM transactions WHERE kind='income' AND " + condition + " ORDER BY date",
            (param,)).fetchall()
        for dt, amount, note in rows:
            s.result.add_widget(make_label("{} | {} Ks | {}".format(dt, money_text(amount), note or ""), 13, WHITE, 30))
        s.result.add_widget(make_label("ထွက်ငွေစာရင်း", 16, LIGHT_GOLD, 32))
        rows = self.db.execute(
            "SELECT date,amount,note FROM transactions WHERE kind='expense' AND " + condition + " ORDER BY date",
            (param,)).fetchall()
        for dt, amount, note in rows:
            s.result.add_widget(make_label("{} | {} Ks | {}".format(dt, money_text(amount), note or ""), 13, WHITE, 30))

    # ---------- Calculator ----------
    def build_calculator_screen(self, screen):
        root = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        screen.add_widget(root)

        # Simple title bar; Android hardware Back returns to Home.
        title = make_label("👑  ZAW Finance", 23, GOLD, 48, "center")
        root.add_widget(title)
        root.add_widget(make_label("Calculator", 25, LIGHT_GOLD, 48, "center"))

        screen.calc_value = "0"
        screen.just_calculated = False
        screen.calc_display = Label(text="0", font_size=sp(38), color=WHITE,
                                    halign="right", valign="middle", **font_args())
        screen.calc_display.size_hint_y = None
        screen.calc_display.height = dp(112)
        screen.calc_display.padding = (dp(18), dp(8))
        screen.calc_display.bind(size=lambda obj, val: setattr(obj, "text_size", (val[0], val[1])))
        with screen.calc_display.canvas.before:
            Color(*DARK_GREEN)
            screen.calc_bg = RoundedRectangle(pos=screen.calc_display.pos,
                                               size=screen.calc_display.size,
                                               radius=[dp(18)])
        screen.calc_display.bind(pos=lambda obj, val: setattr(screen.calc_bg, "pos", val),
                                 size=lambda obj, val: setattr(screen.calc_bg, "size", val))
        root.add_widget(screen.calc_display)

        keys = GridLayout(cols=4, spacing=dp(8), size_hint_y=1)
        key_rows = [
            ("7", "8", "9", "÷"),
            ("4", "5", "6", "×"),
            ("1", "2", "3", "−"),
            ("0", ".", "⌫", "+"),
        ]
        for row in key_rows:
            for key in row:
                is_op = key in ("÷", "×", "−", "+")
                btn = make_button(key, lambda k=key: self.calc_press(screen, k),
                                  color=(0.015, 0.34, 0.12, 1) if not is_op else (0.02, 0.23, 0.09, 1),
                                  height=68, text_color=WHITE)
                btn.font_size = sp(27)
                keys.add_widget(btn)
        root.add_widget(keys)

        bottom = BoxLayout(size_hint_y=None, height=dp(64), spacing=dp(10))
        bottom.add_widget(make_button("ရှင်းလင်းမယ်", lambda: self.calc_clear(screen),
                                      color=(0.68, 0.06, 0.06, 1), height=60))
        bottom.add_widget(make_button("=  တွက်မယ်", lambda: self.calc_evaluate(screen),
                                      color=(0.92, 0.65, 0.05, 1), height=60,
                                      text_color=DARK_GREEN))
        root.add_widget(bottom)
        root.add_widget(make_label("ZAW Finance  •  Gold & Emerald", 12, MUTED, 25, "center"))

    def calc_update(self, screen):
        screen.calc_display.text = screen.calc_value

    def calc_press(self, screen, key):
        if key == "⌫":
            if screen.just_calculated:
                screen.calc_value = "0"
                screen.just_calculated = False
            else:
                screen.calc_value = screen.calc_value[:-1] or "0"
        elif key in ("+", "−", "×", "÷"):
            if screen.calc_value[-1:] in ("+", "−", "×", "÷"):
                screen.calc_value = screen.calc_value[:-1] + key
            else:
                screen.calc_value += key
            screen.just_calculated = False
        elif key == ".":
            # Allow one decimal point in the current number only.
            current = screen.calc_value
            tail = current
            for op in ("+", "−", "×", "÷"):
                if op in tail:
                    tail = tail.split(op)[-1]
            if "." not in tail:
                screen.calc_value = ("0" if current == "0" else current) + "."
            screen.just_calculated = False
        else:
            if screen.just_calculated or screen.calc_value == "0":
                screen.calc_value = key
            else:
                screen.calc_value += key
            screen.just_calculated = False
        self.calc_update(screen)

    def calc_clear(self, screen):
        screen.calc_value = "0"
        screen.just_calculated = False
        self.calc_update(screen)

    def calc_evaluate(self, screen):
        expression = screen.calc_value.replace("×", "*").replace("÷", "/").replace("−", "-")
        allowed = {
            ast.Add: operator.add, ast.Sub: operator.sub,
            ast.Mult: operator.mul, ast.Div: operator.truediv,
            ast.USub: operator.neg, ast.UAdd: operator.pos
        }
        def safe(node):
            if isinstance(node, ast.Expression):
                return safe(node.body)
            if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
                return node.value
            if isinstance(node, ast.BinOp) and type(node.op) in allowed:
                return allowed[type(node.op)](safe(node.left), safe(node.right))
            if isinstance(node, ast.UnaryOp) and type(node.op) in allowed:
                return allowed[type(node.op)](safe(node.operand))
            raise ValueError("Invalid calculation")
        try:
            result = safe(ast.parse(expression, mode="eval"))
            screen.calc_value = money_text(result)
            screen.just_calculated = True
        except ZeroDivisionError:
            screen.calc_value = "0 ဖြင့် စား၍မရပါ"
            screen.just_calculated = True
        except Exception:
            screen.calc_value = "တွက်ချက်မှု မမှန်ပါ"
            screen.just_calculated = True
        self.calc_update(screen)

    # ---------- Settings ----------
    def build_settings_screen(self, screen):
        root = self.page(screen, "ဆက်တင်")
        content = self.add_scroll(root)
        content.add_widget(make_label("ZAW Finance v1.3", 22, GOLD, 45))
        content.add_widget(make_label("ဒေတာများကို ဖုန်းအတွင်း SQLite Database ဖြင့် သိမ်းထားသည်။", 14, WHITE, 55))
        content.add_widget(make_label("Backup ဖိုင်ကို Download Folder ထဲတွင် သိမ်းမည်။", 14, LIGHT_GOLD, 42))
        content.add_widget(make_button("ဒေတာ Backup သိမ်းမယ်", self.backup_database, color=GREEN, height=56))
        content.add_widget(make_button("Backup မှ ဒေတာပြန်ယူမယ်", self.confirm_restore_database, color=BLUE, height=56))
        content.add_widget(make_label("Backup လမ်းကြောင်း:", 14, LIGHT_GOLD, 28))
        content.add_widget(make_label(self.backup_path, 12, MUTED, 52))
        content.add_widget(make_label("သတိ: Restore လုပ်ပါက လက်ရှိ App ထဲရှိ စာရင်းများကို Backup ဖိုင်ထဲရှိ စာရင်းများဖြင့် အစားထိုးမည်။ Restore မလုပ်မီ လက်ရှိဒေတာကို Backup အရင်လုပ်ပါ။", 13, LIGHT_GOLD, 90))
        content.add_widget(make_label("ဖုန်း Settings > Apps > Pydroid 3 > Permissions ထဲတွင် Files and media / Photos and videos ခွင့်ပြုချက် လိုအပ်နိုင်သည်။", 12, MUTED, 75))

    @property
    def backup_path(self):
        return "/storage/emulated/0/Download/ZAW_Finance_Backup.db"

    def backup_database(self):
        try:
            folder = os.path.dirname(self.backup_path)
            os.makedirs(folder, exist_ok=True)
            self.db.commit()
            backup_db = sqlite3.connect(self.backup_path)
            try:
                self.db.backup(backup_db)
                backup_db.commit()
            finally:
                backup_db.close()
            self.message("Backup အောင်မြင်ပါပြီ။ Download Folder ထဲမှာ ZAW_Finance_Backup.db ကို စစ်ပါ။")
        except Exception as e:
            self.message("Backup မအောင်မြင်ပါ။ Storage Permission စစ်ပါ။ " + str(e))

    def confirm_restore_database(self):
        body = BoxLayout(orientation="vertical", padding=dp(12), spacing=dp(10))
        body.add_widget(make_label("Backup ဖိုင်မှ ပြန်ယူမည်ဆိုပါက လက်ရှိစာရင်းများ အစားထိုးသွားပါမည်။ အရင်ဆုံး လက်ရှိဒေတာကို Backup လုပ်ထားပါ။", 14, WHITE, 90))
        actions = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        popup = Popup(title="Restore အတည်ပြုရန်", content=body, size_hint=(0.9, None), height=dp(220), auto_dismiss=False)
        actions.add_widget(make_button("မလုပ်တော့ပါ", popup.dismiss, color=RED, height=44))
        actions.add_widget(make_button("ပြန်ယူမယ်", lambda: (popup.dismiss(), self.restore_database()), color=GREEN, height=44))
        body.add_widget(actions)
        popup.open()

    def restore_database(self):
        try:
            if not os.path.isfile(self.backup_path):
                self.message("Backup ဖိုင်မတွေ့ပါ။ Download Folder ထဲမှာ ZAW_Finance_Backup.db ရှိမရှိ စစ်ပါ။")
                return
            source = sqlite3.connect(self.backup_path)
            try:
                tables = {row[0] for row in source.execute("SELECT name FROM sqlite_master WHERE type='table'")}
                if not {"transactions", "debts"}.issubset(tables):
                    raise ValueError("Backup ဖိုင်သည် ZAW Finance Database မဟုတ်ပါ။")
                source.backup(self.db)
                self.db.commit()
            finally:
                source.close()
            self.message("ဒေတာ Restore အောင်မြင်ပါပြီ။ App ကို ပြန်ဖွင့်ပြီး စာရင်းစစ်ပါ။")
            if self.sm.current in ("income", "expense"):
                self.refresh_transactions(self.sm.current)
            elif self.sm.current == "debt":
                self.refresh_debts()
            elif self.sm.current in ("month", "year"):
                self.refresh_summary(self.sm.current)
        except Exception as e:
            self.message("Restore မအောင်မြင်ပါ။ " + str(e))

    def message(self, text):
        # Simple in-app notice, avoids extra popup dependencies.
        screen = self.sm.current_screen
        if hasattr(screen, "toast_label"):
            screen.remove_widget(screen.toast_label)
        notice = make_label(text, 13, LIGHT_GOLD, 42, "center")
        screen.toast_label = notice
        screen.add_widget(notice)
        from kivy.clock import Clock
        Clock.schedule_once(lambda *_: screen.remove_widget(notice)
                            if notice.parent else None, 2.5)

    def on_stop(self):
        try:
            self.db.commit()
            self.db.close()
        except Exception:
            pass


if __name__ == "__main__":
    ZawFinanceApp().run()
