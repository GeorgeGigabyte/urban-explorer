import os
import json
import math
import time
import random
from datetime import datetime
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.relativelayout import RelativeLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.widget import Widget
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.popup import Popup
from kivy.uix.image import Image
from kivy.core.image import Image as CoreImage
from kivy.graphics import Color, RoundedRectangle, Rectangle, Ellipse, Triangle, Line
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.core.clipboard import Clipboard
from kivy.metrics import dp

QUEST_DB = {
    1: [
        ("LEAF", "Найди живое растение или травинку у дороги", "NATURE"),
        ("SUN", "Сними красивый уличный свет или солнечный блик", "SKY"),
        ("ARCH", "Найди любую арку, мостик или уютный проход", "ANY"),
        ("PALETTE", "Сфотографируй яркий цветной предмет на улице", "BRIGHT"),
        ("CLOCK", "Найди уличные часы или табличку с режимом работы", "ANY")
    ],
    2: [
        ("CAMERA", "Поймай в кадр отражение неба или деревьев в витрине или воде", "SKY"),
        ("BUILDING", "Отыщи здание с необычной кладкой или лепниной на фасаде", "ANY"),
        ("HEART", "Найди дверь или ворота редкого цвета и сними фактуру", "BRIGHT"),
        ("LEAF", "Отыщи место, где природа пробивается сквозь асфальт или камень", "NATURE"),
        ("SEARCH", "Найди на номерах домов или машин зеркальные цифры", "ANY")
    ],
    3: [
        ("COMPASS", "Пройди 300 шагов по незнакомому переулку и сними его конец", "ANY"),
        ("BIRD", "Поймай в кадр уличную птицу или следы животных на земле", "ANY"),
        ("PALETTE", "Собери в одном кадре сразу три разных ярких цвета на улице", "BRIGHT"),
        ("CLOUD", "Сними панораму крыш с необычными облаками на закате или днём", "SKY"),
        ("FLAG", "Отыщи старую историческую табличку или редкий городской артефакт", "ANY")
    ]
}

RANKS = [
    (0, "Начинающий путешественник"),
    (150, "Любознательный следопыт"),
    (400, "Знаток городских тайн"),
    (800, "Мастер открытий"),
    (1500, "Легенда путешествий")
]

THEMES = {
    "Небесная": {
        "bg": (0.94, 0.965, 0.995, 1),
        "card": (1, 1, 1, 0.98),
        "shadow": (0.80, 0.85, 0.93, 0.40),
        "text": (0.12, 0.15, 0.22, 1),
        "subtext": (0.42, 0.48, 0.58, 1),
        "accent": (0.18, 0.50, 0.96, 1),
        "pill_idle": (0.90, 0.93, 0.98, 1),
        "orb1": (0.78, 0.88, 1.0, 0.48),
        "orb2": (0.88, 0.83, 1.0, 0.36),
    },
    "Мятная": {
        "bg": (0.92, 0.98, 0.95, 1),
        "card": (1, 1, 1, 0.98),
        "shadow": (0.75, 0.88, 0.83, 0.40),
        "text": (0.09, 0.20, 0.17, 1),
        "subtext": (0.36, 0.52, 0.46, 1),
        "accent": (0.10, 0.68, 0.46, 1),
        "pill_idle": (0.87, 0.95, 0.91, 1),
        "orb1": (0.72, 0.95, 0.85, 0.50),
        "orb2": (0.80, 0.94, 0.98, 0.40),
    },
    "Вечерняя": {
        "bg": (0.07, 0.08, 0.11, 1),
        "card": (0.13, 0.145, 0.19, 1),
        "shadow": (0.02, 0.02, 0.04, 0.55),
        "text": (0.94, 0.96, 0.99, 1),
        "subtext": (0.62, 0.67, 0.76, 1),
        "accent": (0.28, 0.58, 1.0, 1),
        "pill_idle": (0.19, 0.21, 0.27, 1),
        "orb1": (0.16, 0.28, 0.52, 0.35),
        "orb2": (0.28, 0.18, 0.48, 0.30),
    }
}

ICON_PALETTE = {
    "LEAF": (0.14, 0.72, 0.45, 1),
    "CAMERA": (0.18, 0.50, 0.96, 1),
    "HEART": (0.94, 0.28, 0.52, 1),
    "STAR": (0.96, 0.62, 0.12, 1),
    "SEARCH": (0.52, 0.34, 0.92, 1),
    "COMPASS": (0.12, 0.66, 0.82, 1),
    "SUN": (0.96, 0.52, 0.14, 1),
    "ARCH": (0.25, 0.48, 0.88, 1),
    "BUILDING": (0.36, 0.44, 0.62, 1),
    "PALETTE": (0.90, 0.25, 0.68, 1),
    "BIRD": (0.15, 0.65, 0.88, 1),
    "FLAG": (0.92, 0.32, 0.28, 1),
    "CLOCK": (0.45, 0.38, 0.88, 1),
    "CLOUD": (0.32, 0.68, 0.95, 1),
    "USER": (0.42, 0.36, 0.92, 1),
    "SHARE": (0.14, 0.72, 0.45, 1),
    "FRIENDS": (0.92, 0.45, 0.18, 1),
    "TROPHY": (0.96, 0.62, 0.12, 1),
    "CHOCOLATE": (0.25, 0.25, 0.28, 1),
}
class ThemeBackground(Widget):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.stars = list()
        rng = random.Random(42)
        for _ in range(18):
            self.stars.append((rng.uniform(0.05, 0.95), rng.uniform(0.08, 0.95), rng.uniform(5, 10)))
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *args):
        self.canvas.clear()
        th = THEMES[self.app_ref.current_theme]
        with self.canvas:
            Color(*th["bg"])
            Rectangle(pos=self.pos, size=self.size)

            Color(*th["orb1"])
            Ellipse(pos=(self.right - dp(190), self.top - dp(210)), size=(dp(280), dp(280)))
            Color(*th["orb2"])
            Ellipse(pos=(-dp(90), self.height * 0.42), size=(dp(240), dp(240)))

            ac = th["accent"]
            Color(ac[0], ac[1], ac[2], 0.22)
            for sx, sy, sr in self.stars:
                cx = self.x + self.width * sx
                cy = self.y + self.height * sy
                r = dp(sr)
                Triangle(points=[cx, cy + r, cx - r * 0.3, cy, cx + r * 0.3, cy])
                Triangle(points=[cx, cy - r, cx - r * 0.3, cy, cx + r * 0.3, cy])
                Triangle(points=[cx - r, cy, cx, cy + r * 0.3, cx, cy - r * 0.3])
                Triangle(points=[cx + r, cy, cx, cy + r * 0.3, cx, cy - r * 0.3])

class SmoothCard(BoxLayout):
    def __init__(self, app_ref, radius=24, custom_bg=None, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.radius = dp(radius)
        self.custom_bg = custom_bg
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *args):
        self.canvas.before.clear()
        th = THEMES[self.app_ref.current_theme]
        bg = self.custom_bg if self.custom_bg else th["card"]
        with self.canvas.before:
            Color(*th["shadow"])
            RoundedRectangle(pos=(self.x, self.y - dp(3)), size=self.size, radius=[self.radius])
            Color(*bg)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])

class RoundBtn(Button):
    def __init__(self, btn_color=(0.18, 0.50, 0.96, 1), radius=18, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ""
        self.background_down = ""
        self.background_color = (0, 0, 0, 0)
        self.btn_color = btn_color
        self.radius = dp(radius)
        self.bind(pos=self.redraw, size=self.redraw, state=self.redraw)

    def redraw(self, *args):
        self.canvas.before.clear()
        r, g, b, a = self.btn_color
        if self.state == "down":
            r, g, b = r * 0.86, g * 0.86, b * 0.86
        with self.canvas.before:
            Color(r, g, b, a)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[self.radius])

class RoundedInputBox(BoxLayout):
    def __init__(self, app_ref, **kwargs):
        super().__init__(padding=[dp(14), dp(4)], **kwargs)
        self.app_ref = app_ref
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *args):
        self.canvas.before.clear()
        th = THEMES[self.app_ref.current_theme]
        with self.canvas.before:
            Color(*th["accent"])
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(18)])
            Color(*th["pill_idle"])
            RoundedRectangle(
                pos=(self.x + dp(1.5), self.y + dp(1.5)),
                size=(max(0, self.width - dp(3)), max(0, self.height - dp(3))),
                radius=[dp(16.5)]
            )
class VectorIcon(Widget):
    def __init__(self, icon_type="STAR", icon_color=None, show_bg=True, **kwargs):
        super().__init__(**kwargs)
        self.icon_type = icon_type
        self.icon_color = icon_color or ICON_PALETTE.get(icon_type, (0.18, 0.50, 0.96, 1))
        self.show_bg = show_bg
        self.bind(pos=self.redraw, size=self.redraw)

    def redraw(self, *args):
        self.canvas.clear()
        cx, cy = self.center_x, self.center_y
        rad = min(self.width, self.height) * 0.44
        if rad <= 2:
            return
        r, g, b, _ = self.icon_color
        with self.canvas:
            if self.show_bg:
                Color(r, g, b, 0.16)
                Ellipse(pos=(cx - rad, cy - rad), size=(rad * 2, rad * 2))

            Color(r, g, b, 1)
            ir = rad * 0.54
            t = self.icon_type
            if t == "CHECK":
                Line(points=[cx - ir * 0.8, cy, cx - ir * 0.2, cy - ir * 0.65, cx + ir * 0.9, cy + ir * 0.65], width=dp(2.4))
            elif t == "CHOCOLATE":
                Color(0.22, 0.23, 0.26, 1)
                Rectangle(pos=(cx - ir * 0.55, cy - ir * 0.15), size=(ir * 1.1, ir * 0.95))
                Color(0.85, 0.87, 0.90, 1)
                Line(points=[cx, cy - ir * 0.15, cx, cy + ir * 0.80], width=dp(1.3))
                Line(points=[cx - ir * 0.55, cy + ir * 0.32, cx + ir * 0.55, cy + ir * 0.32], width=dp(1.3))
                Color(0.45, 0.47, 0.52, 1)
                Rectangle(pos=(cx - ir * 0.62, cy - ir * 0.85), size=(ir * 1.24, ir * 0.72))
                Triangle(points=[cx - ir * 0.62, cy - ir * 0.13, cx - ir * 0.90, cy - ir * 0.35, cx - ir * 0.62, cy - ir * 0.45])
                Triangle(points=[cx + ir * 0.62, cy - ir * 0.13, cx + ir * 0.90, cy - ir * 0.35, cx + ir * 0.62, cy - ir * 0.45])
            elif t == "FRIENDS":
                Ellipse(pos=(cx - ir * 0.68, cy + ir * 0.12), size=(ir * 0.58, ir * 0.58))
                Ellipse(pos=(cx - ir * 0.92, cy - ir * 0.72), size=(ir * 1.05, ir * 0.68))
                Ellipse(pos=(cx + ir * 0.12, cy + ir * 0.05), size=(ir * 0.52, ir * 0.52))
                Ellipse(pos=(cx - ir * 0.08, cy - ir * 0.72), size=(ir * 0.96, ir * 0.62))
            elif t == "HEART":
                hr = ir * 0.52
                Ellipse(pos=(cx - hr * 1.8, cy - hr * 0.2), size=(hr * 2, hr * 2))
                Ellipse(pos=(cx - hr * 0.2, cy - hr * 0.2), size=(hr * 2, hr * 2))
                Triangle(points=[cx - hr * 1.75, cy + hr * 0.45, cx + hr * 1.75, cy + hr * 0.45, cx, cy - ir])
            elif t == "CAMERA":
                RoundedRectangle(pos=(cx - ir * 0.95, cy - ir * 0.65), size=(ir * 1.9, ir * 1.3), radius=[dp(4)])
                Color(1, 1, 1, 1)
                Ellipse(pos=(cx - ir * 0.36, cy - ir * 0.36), size=(ir * 0.72, ir * 0.72))
            elif t == "LEAF":
                Ellipse(pos=(cx - ir * 0.65, cy - ir * 0.55), size=(ir * 1.3, ir * 1.1))
                Color(1, 1, 1, 0.85)
                Line(points=[cx - ir * 0.4, cy - ir * 0.3, cx + ir * 0.45, cy + ir * 0.4], width=dp(1.5))
            elif t == "SEARCH":
                Line(circle=(cx - ir * 0.15, cy + ir * 0.15, ir * 0.62), width=dp(2.0))
                Line(points=[cx + ir * 0.3, cy - ir * 0.3, cx + ir * 0.85, cy - ir * 0.85], width=dp(2.2))
            elif t == "SUN":
                Ellipse(pos=(cx - ir * 0.5, cy - ir * 0.5), size=(ir, ir))
                for a in range(0, 360, 45):
                    ang = math.radians(a)
                    Line(points=[cx + math.cos(ang) * ir * 0.68, cy + math.sin(ang) * ir * 0.68,
                                 cx + math.cos(ang) * ir * 0.98, cy + math.sin(ang) * ir * 0.98], width=dp(1.6))
            elif t == "ARCH":
                Line(points=[cx - ir * 0.75, cy - ir * 0.7, cx - ir * 0.75, cy + ir * 0.1], width=dp(2.2))
                Line(points=[cx + ir * 0.75, cy - ir * 0.7, cx + ir * 0.75, cy + ir * 0.1], width=dp(2.2))
                Line(circle=(cx, cy + ir * 0.1, ir * 0.75, -90, 90), width=dp(2.2))
            elif t == "BUILDING":
                Rectangle(pos=(cx - ir * 0.65, cy - ir * 0.85), size=(ir * 1.3, ir * 1.7))
                Color(1, 1, 1, 0.9)
                Rectangle(pos=(cx - ir * 0.35, cy + ir * 0.2), size=(ir * 0.25, ir * 0.3))
                Rectangle(pos=(cx + ir * 0.1, cy + ir * 0.2), size=(ir * 0.25, ir * 0.3))
                Rectangle(pos=(cx - ir * 0.35, cy - ir * 0.3), size=(ir * 0.25, ir * 0.3))
                Rectangle(pos=(cx + ir * 0.1, cy - ir * 0.3), size=(ir * 0.25, ir * 0.3))
            elif t == "PALETTE":
                Ellipse(pos=(cx - ir * 0.85, cy - ir * 0.75), size=(ir * 1.7, ir * 1.5))
                Color(1, 1, 1, 0.95)
                Ellipse(pos=(cx - ir * 0.45, cy + ir * 0.1), size=(ir * 0.32, ir * 0.32))
                Ellipse(pos=(cx + ir * 0.15, cy + ir * 0.15), size=(ir * 0.32, ir * 0.32))
                Ellipse(pos=(cx + ir * 0.2, cy - ir * 0.35), size=(ir * 0.32, ir * 0.32))
            elif t == "BIRD":
                Triangle(points=[cx - ir * 0.85, cy, cx, cy + ir * 0.6, cx + ir * 0.3, cy])
                Triangle(points=[cx - ir * 0.2, cy, cx + ir * 0.85, cy + ir * 0.45, cx + ir * 0.4, cy - ir * 0.35])
            elif t == "FLAG":
                Line(points=[cx - ir * 0.55, cy - ir * 0.85, cx - ir * 0.55, cy + ir * 0.85], width=dp(2.2))
                Triangle(points=[cx - ir * 0.55, cy + ir * 0.85, cx + ir * 0.8, cy + ir * 0.4, cx - ir * 0.55, cy - ir * 0.05])
            elif t == "CLOCK":
                Line(circle=(cx, cy, ir * 0.85), width=dp(2.0))
                Line(points=[cx, cy, cx, cy + ir * 0.55], width=dp(2.0))
                Line(points=[cx, cy, cx + ir * 0.45, cy], width=dp(2.0))
            elif t == "CLOUD":
                Ellipse(pos=(cx - ir * 0.85, cy - ir * 0.35), size=(ir * 0.9, ir * 0.7))
                Ellipse(pos=(cx - ir * 0.35, cy - ir * 0.2), size=(ir * 1.0, ir * 0.85))
                Ellipse(pos=(cx + ir * 0.15, cy - ir * 0.35), size=(ir * 0.8, ir * 0.65))
            elif t == "USER":
                Ellipse(pos=(cx - ir * 0.38, cy + ir * 0.1), size=(ir * 0.76, ir * 0.76))
                Ellipse(pos=(cx - ir * 0.72, cy - ir * 0.85), size=(ir * 1.44, ir * 0.85))
            elif t == "SHARE":
                Line(points=[cx + ir * 0.5, cy + ir * 0.55, cx - ir * 0.5, cy, cx + ir * 0.5, cy - ir * 0.55], width=dp(2.0))
                Ellipse(pos=(cx + ir * 0.3, cy + ir * 0.35), size=(ir * 0.42, ir * 0.42))
                Ellipse(pos=(cx - ir * 0.72, cy - ir * 0.21), size=(ir * 0.42, ir * 0.42))
                Ellipse(pos=(cx + ir * 0.3, cy - ir * 0.77), size=(ir * 0.42, ir * 0.42))
            elif t == "TROPHY":
                Rectangle(pos=(cx - ir * 0.55, cy - ir * 0.05), size=(ir * 1.1, ir * 0.8))
                Line(points=[cx, cy - ir * 0.05, cx, cy - ir * 0.65], width=dp(2.4))
                Line(points=[cx - ir * 0.5, cy - ir * 0.65, cx + ir * 0.5, cy - ir * 0.65], width=dp(2.4))
            elif t == "COMPASS":
                Line(circle=(cx, cy, ir * 0.88), width=dp(1.6))
                Triangle(points=[cx, cy + ir * 0.75, cx - ir * 0.25, cy, cx + ir * 0.25, cy])
                Color(r, g, b, 0.45)
                Triangle(points=[cx, cy - ir * 0.75, cx - ir * 0.25, cy, cx + ir * 0.25, cy])
            else:
                Triangle(points=[cx, cy + ir, cx - ir * 0.35, cy, cx + ir * 0.35, cy])
                Triangle(points=[cx, cy - ir, cx - ir * 0.35, cy, cx + ir * 0.35, cy])
                Triangle(points=[cx - ir, cy, cx, cy + ir * 0.35, cx, cy - ir * 0.35])
                Triangle(points=[cx + ir, cy, cx, cy + ir * 0.35, cx, cy - ir * 0.35])
class LetterAvatar(BoxLayout):
    def __init__(self, letter="П", bg_color=(0.18, 0.50, 0.96, 1), **kwargs):
        super().__init__(**kwargs)
        self.letter = letter
        self.bg_color = bg_color
        self.lbl = Label(text=letter, font_size="20sp", bold=True, color=(1, 1, 1, 1))
        self.add_widget(self.lbl)
        self.bind(pos=self.redraw, size=self.redraw)

    def set_data(self, letter, bg_color):
        self.letter = letter
        self.bg_color = bg_color
        self.lbl.text = letter
        self.redraw()

    def redraw(self, *args):
        self.canvas.before.clear()
        rad = min(self.width, self.height) * 0.45
        if rad <= 2:
            return
        with self.canvas.before:
            Color(*self.bg_color)
            Ellipse(pos=(self.center_x - rad, self.center_y - rad), size=(rad * 2, rad * 2))


class NavTabButton(BoxLayout):
    def __init__(self, text, icon_type, on_select, **kwargs):
        super().__init__(orientation="vertical", padding=[dp(2), dp(4)], spacing=dp(2), **kwargs)
        self.icon_type = icon_type
        self.on_select = on_select
        self.bg_col = (0.90, 0.93, 0.98, 1)

        self.icon = VectorIcon(icon_type=icon_type, show_bg=False, size_hint_y=0.56)
        self.lbl = Label(text=text, font_size="10.5sp", bold=True, size_hint_y=0.44)
        self.add_widget(self.icon)
        self.add_widget(self.lbl)
        self.bind(pos=self.redraw, size=self.redraw)

    def set_active(self, active, th):
        if active:
            self.bg_col = th["accent"]
            self.lbl.color = (1, 1, 1, 1)
            self.icon.icon_color = (1, 1, 1, 1)
        else:
            self.bg_col = th["pill_idle"]
            self.lbl.color = th["text"]
            self.icon.icon_color = ICON_PALETTE.get(self.icon_type, th["accent"])
        self.icon.redraw()
        self.redraw()

    def redraw(self, *args):
        self.canvas.before.clear()
        with self.canvas.before:
            Color(*self.bg_col)
            RoundedRectangle(pos=self.pos, size=self.size, radius=[dp(15)])

    def on_touch_down(self, touch):
        if self.collide_point(*touch.pos):
            self.on_select()
            return True
        return super().on_touch_down(touch)

class QuestCardWidget(SmoothCard):
    def __init__(self, app_ref, icon_type, text, check_rule, on_press_submit, **kwargs):
        super().__init__(
            app_ref=app_ref,
            radius=22,
            orientation="horizontal",
            padding=[dp(12), dp(8)],
            spacing=dp(8),
            **kwargs
        )
        self.quest_text = text
        self.check_rule = check_rule
        self.verified = False
        self.has_photo = False
        self.on_press_submit = on_press_submit

        col = ICON_PALETTE.get(icon_type, (0.18, 0.50, 0.96, 1))
        self.icon = VectorIcon(icon_type=icon_type, icon_color=col, size_hint_x=0.16)

        th = THEMES[app_ref.current_theme]
        self.lbl = Label(
            text=text,
            font_size="13sp",
            color=th["text"],
            halign="left",
            valign="middle",
            size_hint_x=0.57
        )
        self.lbl.bind(size=lambda inst, val: setattr(inst, "text_size", (val[0], None)))

        self.btn = RoundBtn(
            text="Сдать",
            btn_color=th["accent"],
            radius=15,
            size_hint_x=0.27,
            font_size="12.5sp",
            bold=True,
            color=(1, 1, 1, 1)
        )
        self.btn.bind(on_press=lambda *a: self.on_press_submit(self))

        self.add_widget(self.icon)
        self.add_widget(self.lbl)
        self.add_widget(self.btn)

    def apply_theme(self):
        th = THEMES[self.app_ref.current_theme]
        if not self.verified:
            self.custom_bg = None
            self.lbl.color = th["text"]
            self.btn.btn_color = th["accent"]
            self.btn.redraw()
        self.redraw()

    def set_done(self, with_photo=False):
        self.verified = True
        self.has_photo = with_photo
        is_dark = self.app_ref.current_theme == "Вечерняя"
        self.custom_bg = (0.10, 0.24, 0.18, 1) if is_dark else (0.90, 0.98, 0.93, 1)
        self.icon.icon_type = "CHECK"
        self.icon.icon_color = (0.14, 0.74, 0.46, 1)
        self.icon.redraw()
        self.lbl.color = (0.65, 0.96, 0.80, 1) if is_dark else (0.10, 0.42, 0.28, 1)
        self.btn.text = "Готово"
        self.btn.btn_color = (0.14, 0.74, 0.46, 1)
        self.btn.redraw()
        self.redraw()
class PhotoLensPopup(Popup):
    def __init__(self, check_rule, walk_start_ts, on_photo_confirmed, **kwargs):
        super().__init__(
            title="Фото-объектив: выберите свежий снимок находки",
            size_hint=(0.94, 0.88),
            separator_color=(0.18, 0.50, 0.96, 1),
            **kwargs
        )
        self.check_rule = check_rule
        self.walk_start_ts = walk_start_ts
        self.on_photo_confirmed = on_photo_confirmed
        self.selected_path = None

        root = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))

        self.preview_box = RelativeLayout(size_hint_y=0.50)
        with self.preview_box.canvas.before:
            Color(0.11, 0.12, 0.16, 1)
            self.bg_rect = RoundedRectangle(pos=(0, 0), size=self.preview_box.size, radius=[dp(16)])
        self.preview_box.bind(size=lambda i, v: setattr(self.bg_rect, "size", v))

        self.placeholder_lbl = Label(
            text="Нажмите «Камера Android», сделайте живой снимок\nи выберите его из ленты ниже (скриншоты блокируются)",
            halign="center",
            font_size="13.5sp",
            color=(0.82, 0.86, 0.92, 1)
        )
        self.placeholder_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0] - dp(20), None)))
        self.preview_box.add_widget(self.placeholder_lbl)

        self.preview_img = Image(allow_stretch=True, keep_ratio=True, opacity=0)
        self.preview_box.add_widget(self.preview_img)
        root.add_widget(self.preview_box)

        self.check_status = Label(
            text="Анти-фейк активен: проверяются свежесть и текстура кадра",
            font_size="12sp",
            color=(0.45, 0.82, 1.0, 1),
            halign="center",
            size_hint_y=0.08
        )
        self.check_status.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        root.add_widget(self.check_status)

        btn_row = BoxLayout(size_hint_y=0.10, spacing=dp(8))
        btn_cam = RoundBtn(text="Камера Android", btn_color=(0.18, 0.50, 0.96, 1), radius=15, bold=True, font_size="13.5sp")
        self.btn_confirm = RoundBtn(text="Подтвердить (+60 XP)", btn_color=(0.14, 0.72, 0.45, 1), radius=15, bold=True, font_size="13.5sp")
        btn_cam.bind(on_press=self.launch_android_camera)
        self.btn_confirm.bind(on_press=self.verify_and_accept)
        btn_row.add_widget(btn_cam)
        btn_row.add_widget(self.btn_confirm)
        root.add_widget(btn_row)

        lbl_gal = Label(text="Снимки с устройства (нажмите для выбора):", size_hint_y=0.05, font_size="12.5sp", color=(0.9, 0.92, 0.96, 1))
        root.add_widget(lbl_gal)

        scroll = ScrollView(size_hint_y=0.19, do_scroll_y=False)
        strip = BoxLayout(orientation="horizontal", size_hint_x=None, spacing=dp(8), padding=[dp(4), dp(4)])
        strip.bind(minimum_width=strip.setter("width"))

        photos = self._scan_photos(limit=20)
        if not photos:
            strip.width = dp(280)
            strip.add_widget(Label(text="Фото не найдены. Нажмите «Камера Android»", font_size="12.5sp"))
        else:
            for p_path in photos:
                item_box = RelativeLayout(size_hint=(None, 1), width=dp(86))
                im = Image(source=p_path, allow_stretch=True, keep_ratio=True)
                overlay_btn = Button(background_normal="", background_color=(0, 0, 0, 0))
                overlay_btn.bind(on_press=lambda inst, path=p_path: self.select_photo(path))
                item_box.add_widget(im)
                item_box.add_widget(overlay_btn)
                strip.add_widget(item_box)

        scroll.add_widget(strip)
        root.add_widget(scroll)

        btn_close = RoundBtn(text="Отмена", btn_color=(0.35, 0.38, 0.45, 1), radius=14, size_hint_y=0.08, font_size="13sp")
        btn_close.bind(on_press=self.dismiss)
        root.add_widget(btn_close)

        self.content = root

    def _scan_photos(self, limit=20):
        found = list()
        folders = ["/sdcard/DCIM/Camera", "/sdcard/Pictures", "/sdcard/DCIM"]
        for folder in folders:
            if os.path.exists(folder):
                try:
                    for fname in os.listdir(folder):
                        if "screenshot" in fname.lower():
                            continue
                        if fname.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
                            full = os.path.join(folder, fname)
                            found.append((os.path.getmtime(full), full))
                except Exception:
                    pass
        found.sort(reverse=True)
        return [item[1] for item in found[:limit]]

    def launch_android_camera(self, *args):
        try:
            os.system("am start -a android.media.action.IMAGE_CAPTURE")
            self.check_status.text = "Сделайте снимок в камере, вернитесь и заново откройте объектив"
        except Exception:
            self.check_status.text = "Откройте камеру телефона, сделайте снимок и выберите его в ленте"

    def select_photo(self, path):
        self.selected_path = path
        self.placeholder_lbl.opacity = 0
        self.preview_img.source = path
        self.preview_img.reload()
        self.preview_img.opacity = 1
        self.check_status.text = "Кадр выбран. Нажмите «Подтвердить» для проверки"
        self.check_status.color = (0.45, 0.85, 1.0, 1)

    def _analyze_photo_content(self, path):
        fname = os.path.basename(path).lower()
        if "screenshot" in fname or "screen" in fname:
            return False, "Скриншоты запрещены! Сделайте реальное фото камерой"

        try:
            mtime = os.path.getmtime(path)
            if mtime < self.walk_start_ts - 60:
                return False, "Это старое фото! Сделайте свежий кадр во время прогулки"
        except Exception:
            pass

        try:
            ci = CoreImage(path, keep_data=True)
            tex = ci.texture
            if not tex:
                return True, "OK"
            pixels = tex.pixels
            step = max(8, (len(pixels) // 4 // 400) * 4)

            total_samples = 0
            bright_colorful = 0
            green_nature = 0
            blue_sky = 0
            luma_sum = 0
            edge_diffs = 0
            prev_luma = None

            for i in range(0, len(pixels) - 3, step):
                r, g, b = pixels[i], pixels[i + 1], pixels[i + 2]
                luma = 0.299 * r + 0.587 * g + 0.114 * b
                luma_sum += luma
                total_samples += 1

                if prev_luma is not None and abs(luma - prev_luma) > 14:
                    edge_diffs += 1
                prev_luma = luma

                max_c = max(r, g, b)
                min_c = min(r, g, b)
                if max_c - min_c > 65 and max_c > 110:
                    bright_colorful += 1
                if g > r + 18 and g > b + 18 and g > 55:
                    green_nature += 1
                if b > r + 22 and b > 100:
                    blue_sky += 1

            if total_samples == 0:
                return True, "OK"

            avg_luma = luma_sum / total_samples
            texture_ratio = edge_diffs / total_samples

            if avg_luma < 30:
                return False, "Снимок слишком тёмный (похоже на закрытый объектив)"
            if texture_ratio < 0.12:
                return False, "Кадр слишком однотонный (похоже на экран или гладкую стену)!"

            if self.check_rule == "BRIGHT" and (bright_colorful / total_samples) < 0.09:
                return False, "Мало ярких цветов! Найди более красочный уличный объект"
            if self.check_rule == "NATURE" and (green_nature / total_samples) < 0.08:
                return False, "Не видно живой зелени! Сними траву, листья или дерево"
            if self.check_rule == "SKY" and (blue_sky / total_samples) < 0.07 and avg_luma < 145:
                return False, "Не похоже на небо или отражение! Сними на улице при свете"

            return True, "Живой кадр подтверждён! Проверка пройдена"
        except Exception:
            return True, "Кадр принят"

    def verify_and_accept(self, *args):
        if not self.selected_path:
            self.check_status.text = "Сначала выберите снимок из ленты внизу!"
            self.check_status.color = (1.0, 0.45, 0.45, 1)
            return

        ok, msg = self._analyze_photo_content(self.selected_path)
        if not ok:
            self.check_status.text = msg
            self.check_status.color = (1.0, 0.42, 0.42, 1)
            return

        self.dismiss()
        self.on_photo_confirmed(self.selected_path)
class PrizesPopup(Popup):
    def __init__(self, friends_list, current_user, **kwargs):
        super().__init__(
            title="Призовой фонд челленджа",
            size_hint=(0.90, 0.68),
            separator_color=(0.96, 0.62, 0.12, 1),
            **kwargs
        )
        self.prizes = [
            "Большая плитка молочного шоколада с орехами",
            "Стакан любимого какао или рафа после прогулки",
            "Право выбрать маршрут и тему следующей прогулки",
            "Вкусный круассан или десерт из ближайшей пекарни",
            "Звание «Главный следопыт недели» и выбор фильма вечером"
        ]
        self.prize_idx = 0

        root = BoxLayout(orientation="vertical", padding=dp(16), spacing=dp(12))

        top_icon_row = BoxLayout(size_hint_y=0.22, spacing=dp(10))
        choc_icon = VectorIcon(icon_type="CHOCOLATE", icon_color=(0.25, 0.25, 0.28, 1), size_hint_x=0.28)
        header_lbl = Label(
            text="[b]Награда победителю[/b]\n[size=12sp]Забирает тот, кто первым закроет все 3 миссии[/size]",
            markup=True,
            halign="left",
            valign="middle",
            size_hint_x=0.72
        )
        header_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        top_icon_row.add_widget(choc_icon)
        top_icon_row.add_widget(header_lbl)
        root.add_widget(top_icon_row)

        self.prize_lbl = Label(
            text=f"Текущий приз:\n«{self.prizes[0]}»",
            font_size="15sp",
            bold=True,
            color=(1.0, 0.86, 0.38, 1),
            halign="center",
            valign="middle",
            size_hint_y=0.28
        )
        self.prize_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        root.add_widget(self.prize_lbl)

        participants = [current_user] + friends_list
        p_text = "Участники розыгрыша: " + ", ".join(participants[:4])
        self.part_lbl = Label(text=p_text, font_size="12.5sp", color=(0.82, 0.86, 0.92, 1), halign="center", size_hint_y=0.14)
        self.part_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        root.add_widget(self.part_lbl)

        btn_row = BoxLayout(size_hint_y=0.18, spacing=dp(10))
        btn_roll = RoundBtn(text="Другой приз", btn_color=(0.18, 0.50, 0.96, 1), radius=15, bold=True, font_size="13.5sp")
        btn_claim = RoundBtn(text="Забрать приз!", btn_color=(0.14, 0.72, 0.45, 1), radius=15, bold=True, font_size="13.5sp")
        btn_roll.bind(on_press=self.next_prize)
        btn_claim.bind(on_press=self.claim_prize)
        btn_row.add_widget(btn_roll)
        btn_row.add_widget(btn_claim)
        root.add_widget(btn_row)

        btn_close = RoundBtn(text="Закрыть", btn_color=(0.35, 0.38, 0.45, 1), radius=14, size_hint_y=0.14, font_size="13sp")
        btn_close.bind(on_press=self.dismiss)
        root.add_widget(btn_close)

        self.content = root

    def next_prize(self, *args):
        self.prize_idx = (self.prize_idx + 1) % len(self.prizes)
        self.prize_lbl.text = f"Текущий приз:\n«{self.prizes[self.prize_idx]}»"

    def claim_prize(self, *args):
        self.prize_lbl.text = f"Приз закреплён за победителем!\n«{self.prizes[self.prize_idx]}»"
        self.prize_lbl.color = (0.35, 0.98, 0.62, 1)
class UrbanExplorerApp(App):
    def build(self):
        self.save_file = os.path.join(self.user_data_dir, "explorer_v5.json")
        self.user_name = "Путешественник"
        self.avatar_mode = "LETTER"
        self.avatar_letter = "П"
        self.avatar_icon = "STAR"
        self.current_theme = "Небесная"
        self.xp = 0
        self.walks_done = 0
        self.missions_done = 0
        self.photos_done = 0
        self.friends = ["Алиса", "Максим"]
        self._load_data()

        self.elapsed_sec = 0
        self.walk_start_ts = time.time()
        self.min_walk_sec = 20
        self.walk_rewarded = False
        self.cards = list()
        self.all_cards = list()

        root = FloatLayout()
        self.bg_layer = ThemeBackground(app_ref=self)
        root.add_widget(self.bg_layer)

        shell = BoxLayout(orientation="vertical", padding=[dp(12), dp(14), dp(12), dp(10)], spacing=dp(10))

        self.screen_area = BoxLayout(orientation="vertical", size_hint_y=0.89)
        shell.add_widget(self.screen_area)

        self.nav_card = SmoothCard(app_ref=self, orientation="horizontal", size_hint_y=0.11, padding=[dp(6), dp(6)], spacing=dp(6), radius=24)
        self.all_cards.append(self.nav_card)

        self.nav_walk_btn = NavTabButton("Маршрут", "COMPASS", lambda: self.show_tab("WALK"))
        self.nav_prof_btn = NavTabButton("Профиль", "USER", lambda: self.show_tab("PROFILE"))
        self.nav_share_btn = NavTabButton("Поделиться", "SHARE", lambda: self.show_tab("SHARE"))
        self.nav_friends_btn = NavTabButton("Друзья", "FRIENDS", lambda: self.show_tab("FRIENDS"))

        self.nav_card.add_widget(self.nav_walk_btn)
        self.nav_card.add_widget(self.nav_prof_btn)
        self.nav_card.add_widget(self.nav_share_btn)
        self.nav_card.add_widget(self.nav_friends_btn)
        shell.add_widget(self.nav_card)

        root.add_widget(shell)

        self._build_walk_view()
        self._build_profile_view()
        self._build_share_view()
        self._build_friends_view()

        self.active_tab = "WALK"
        self.apply_theme_colors()
        self.show_tab("WALK")
        self.start_new_walk()
        Clock.schedule_interval(self._tick, 1.0)
        return root

    def _build_walk_view(self):
        self.walk_view = BoxLayout(orientation="vertical", spacing=dp(10))

        header = SmoothCard(app_ref=self, orientation="horizontal", size_hint_y=0.19, padding=[dp(14), dp(10)], spacing=dp(10), radius=24)
        self.all_cards.append(header)

        self.header_av_box = RelativeLayout(size_hint_x=0.18)
        self.header_icon_av = VectorIcon(icon_type=self.avatar_icon)
        self.header_let_av = LetterAvatar(letter=self.avatar_letter)
        self.header_av_box.add_widget(self.header_icon_av)
        self.header_av_box.add_widget(self.header_let_av)

        info_col = BoxLayout(orientation="vertical", spacing=dp(4), size_hint_x=0.82)
        self.title_lbl = Label(text="", font_size="15sp", bold=True, halign="left", valign="middle", size_hint_y=0.45)
        self.title_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        self.sub_xp_lbl = Label(text="", font_size="12sp", halign="left", valign="middle", size_hint_y=0.33)
        self.sub_xp_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        self.prog_bar = Widget(size_hint_y=0.22)
        self.prog_bar.bind(pos=self._draw_bar, size=self._draw_bar)

        info_col.add_widget(self.title_lbl)
        info_col.add_widget(self.sub_xp_lbl)
        info_col.add_widget(self.prog_bar)

        header.add_widget(self.header_av_box)
        header.add_widget(info_col)
        self.walk_view.add_widget(header)

        mode_card = SmoothCard(app_ref=self, orientation="horizontal", size_hint_y=0.10, padding=[dp(12), dp(6)], spacing=dp(8), radius=20)
        self.all_cards.append(mode_card)

        self.diff_lbl = Label(text="Сложность: I уровень", font_size="13.5sp", bold=True, halign="left", valign="middle", size_hint_x=0.68)
        self.diff_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        self.timer_lbl = Label(text="00:00", font_size="16sp", bold=True, color=(0.14, 0.70, 0.46, 1), size_hint_x=0.32)
        mode_card.add_widget(self.diff_lbl)
        mode_card.add_widget(self.timer_lbl)
        self.walk_view.add_widget(mode_card)

        self.missions_box = BoxLayout(orientation="vertical", size_hint_y=0.55, spacing=dp(8))
        self.walk_view.add_widget(self.missions_box)

        act_row = BoxLayout(size_hint_y=0.10, spacing=dp(8))
        self.btn_reroll = RoundBtn(text="Обновить", radius=16, font_size="13.5sp", bold=True, size_hint_x=0.38)
        self.btn_finish = RoundBtn(text="Завершить прогулку", btn_color=(0.14, 0.72, 0.45, 1), radius=16, font_size="13.5sp", bold=True, size_hint_x=0.62)
        self.btn_reroll.bind(on_press=lambda *a: self.start_new_walk())
        self.btn_finish.bind(on_press=self.finish_walk)

        act_row.add_widget(self.btn_reroll)
        act_row.add_widget(self.btn_finish)
        self.walk_view.add_widget(act_row)

        self.status_lbl = Label(text="Сделайте свежее фото камерой для проверки миссии", font_size="11.5sp", size_hint_y=0.06)
        self.walk_view.add_widget(self.status_lbl)

    def _build_profile_view(self):
        self.profile_view = BoxLayout(orientation="vertical", spacing=dp(8))

        top_card = SmoothCard(app_ref=self, orientation="vertical", padding=[dp(14), dp(10)], spacing=dp(6), radius=24, size_hint_y=0.52)
        self.all_cards.append(top_card)

        id_row = BoxLayout(size_hint_y=0.28, spacing=dp(10))
        self.prof_av_box = RelativeLayout(size_hint_x=0.22)
        self.prof_icon_av = VectorIcon(icon_type=self.avatar_icon)
        self.prof_let_av = LetterAvatar(letter=self.avatar_letter)
        self.prof_av_box.add_widget(self.prof_icon_av)
        self.prof_av_box.add_widget(self.prof_let_av)

        self.input_box = RoundedInputBox(app_ref=self, size_hint_x=0.50)
        self.name_input = TextInput(
            text=self.user_name,
            hint_text="Ваше имя...",
            multiline=False,
            font_size="14sp",
            background_normal="",
            background_active="",
            background_color=(0, 0, 0, 0)
        )
        self.input_box.add_widget(self.name_input)

        self.btn_save_name = RoundBtn(text="ОК", radius=16, font_size="13.5sp", bold=True, size_hint_x=0.28)
        self.btn_save_name.bind(on_press=self.save_user_name)

        id_row.add_widget(self.prof_av_box)
        id_row.add_widget(self.input_box)
        id_row.add_widget(self.btn_save_name)
        top_card.add_widget(id_row)

        self.let_title_lbl = Label(text="Буква для профиля:", font_size="12sp", size_hint_y=0.12)
        top_card.add_widget(self.let_title_lbl)

        let_row = BoxLayout(size_hint_y=0.20, spacing=dp(6))
        for ch in ["А", "М", "Д", "К", "С", "В", "Е", "П"]:
            lb = RoundBtn(text=ch, radius=12, font_size="13sp", bold=True)
            lb.bind(on_press=lambda inst, c=ch: self.set_letter_avatar(c))
            let_row.add_widget(lb)
        top_card.add_widget(let_row)

        self.av_title_lbl = Label(text="Или выберите цветной значок:", font_size="12sp", size_hint_y=0.12)
        top_card.add_widget(self.av_title_lbl)

        av_row = BoxLayout(size_hint_y=0.28, spacing=dp(6))
        for ic_code in ["STAR", "COMPASS", "LEAF", "HEART", "SUN", "BIRD"]:
            ic_btn = Button(background_normal="", background_color=(0, 0, 0, 0))
            ic_widget = VectorIcon(icon_type=ic_code, icon_color=ICON_PALETTE[ic_code])
            ic_btn.add_widget(ic_widget)
            ic_widget.pos = ic_btn.pos
            ic_widget.size = ic_btn.size
            ic_btn.bind(pos=lambda inst, val, w=ic_widget: setattr(w, "pos", val))
            ic_btn.bind(size=lambda inst, val, w=ic_widget: setattr(w, "size", val))
            ic_btn.bind(on_press=lambda inst, c=ic_code: self.set_icon_avatar(c))
            av_row.add_widget(ic_btn)
        top_card.add_widget(av_row)
        self.profile_view.add_widget(top_card)

        th_card = SmoothCard(app_ref=self, orientation="vertical", padding=[dp(14), dp(8)], spacing=dp(4), radius=22, size_hint_y=0.20)
        self.all_cards.append(th_card)
        self.th_title_lbl = Label(text="Тема оформления:", font_size="12sp", size_hint_y=0.32)
        th_card.add_widget(self.th_title_lbl)

        th_row = BoxLayout(size_hint_y=0.68, spacing=dp(8))
        th_colors = {
            "Небесная": (0.18, 0.50, 0.96, 1),
            "Мятная": (0.10, 0.68, 0.46, 1),
            "Вечерняя": (0.16, 0.18, 0.25, 1)
        }
        for t_name, t_col in th_colors.items():
            tb = RoundBtn(text=t_name, btn_color=t_col, radius=14, font_size="12.5sp", bold=True)
            tb.bind(on_press=lambda inst, tn=t_name: self.change_theme(tn))
            th_row.add_widget(tb)
        th_card.add_widget(th_row)
        self.profile_view.add_widget(th_card)

        stat_card = SmoothCard(app_ref=self, orientation="vertical", padding=[dp(12), dp(8)], radius=22, size_hint_y=0.28)
        self.all_cards.append(stat_card)
        self.profile_stats_lbl = Label(text="", font_size="13sp", halign="center", valign="middle")
        stat_card.add_widget(self.profile_stats_lbl)
        self.profile_view.add_widget(stat_card)
    def _build_share_view(self):
        self.share_view = BoxLayout(orientation="vertical", spacing=dp(12))
        card = SmoothCard(app_ref=self, orientation="vertical", padding=[dp(20), dp(20)], spacing=dp(14), radius=26)
        self.all_cards.append(card)

        self.share_title_lbl = Label(text="Поделиться успехами", font_size="19sp", bold=True, size_hint_y=0.16)
        card.add_widget(self.share_title_lbl)

        self.share_preview_lbl = Label(text="", font_size="14.5sp", halign="center", size_hint_y=0.44)
        self.share_preview_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        card.add_widget(self.share_preview_lbl)

        self.btn_copy = RoundBtn(text="Скопировать текст достижения", radius=16, font_size="14sp", bold=True, size_hint_y=0.18)
        btn_shot = RoundBtn(text="Сохранить открытку в галерею", btn_color=(0.14, 0.72, 0.45, 1), radius=16, font_size="14sp", bold=True, size_hint_y=0.18)

        self.btn_copy.bind(on_press=self.copy_share_text)
        btn_shot.bind(on_press=self.save_postcard)

        card.add_widget(self.btn_copy)
        card.add_widget(btn_shot)
        self.share_feedback = Label(text="", font_size="12.5sp", color=(0.14, 0.68, 0.45, 1), size_hint_y=0.10)
        card.add_widget(self.share_feedback)
        self.share_view.add_widget(card)

    def _build_friends_view(self):
        self.friends_view = BoxLayout(orientation="vertical", spacing=dp(10))

        f_card = SmoothCard(app_ref=self, orientation="vertical", padding=[dp(16), dp(14)], spacing=dp(10), radius=24, size_hint_y=0.76)
        self.all_cards.append(f_card)

        self.fr_title_lbl = Label(text="Совместные челленджи", font_size="18sp", bold=True, size_hint_y=0.14)
        f_card.add_widget(self.fr_title_lbl)

        add_row = BoxLayout(size_hint_y=0.16, spacing=dp(8))
        self.fr_input_box = RoundedInputBox(app_ref=self, size_hint_x=0.68)
        self.fr_input = TextInput(
            hint_text="Имя друга или код...",
            multiline=False,
            font_size="14sp",
            background_normal="",
            background_active="",
            background_color=(0, 0, 0, 0)
        )
        self.fr_input_box.add_widget(self.fr_input)

        self.btn_add_fr = RoundBtn(text="Добавить", radius=16, font_size="13sp", bold=True, size_hint_x=0.32)
        self.btn_add_fr.bind(on_press=self.add_friend)
        add_row.add_widget(self.fr_input_box)
        add_row.add_widget(self.btn_add_fr)
        f_card.add_widget(add_row)

        self.fr_list_lbl = Label(text="", font_size="13.5sp", halign="center", valign="middle", size_hint_y=0.46)
        self.fr_list_lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        f_card.add_widget(self.fr_list_lbl)

        self.btn_invite = RoundBtn(text="Скопировать код приглашения", radius=16, font_size="13.5sp", bold=True, size_hint_y=0.20)
        self.btn_invite.bind(on_press=self.copy_invite_code)
        f_card.add_widget(self.btn_invite)
        self.friends_view.add_widget(f_card)

        prize_card = SmoothCard(app_ref=self, orientation="horizontal", padding=[dp(14), dp(8)], spacing=dp(10), radius=22, size_hint_y=0.24)
        self.all_cards.append(prize_card)

        choc_icon = VectorIcon(icon_type="CHOCOLATE", icon_color=(0.25, 0.25, 0.28, 1), size_hint_x=0.22)
        p_info = BoxLayout(orientation="vertical", size_hint_x=0.46)
        self.p_card_title = Label(text="Призы челленджа", font_size="14.5sp", bold=True, halign="left", valign="bottom")
        self.p_card_title.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        self.p_card_sub = Label(text="Забирает победитель!", font_size="12sp", halign="left", valign="top")
        self.p_card_sub.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))
        p_info.add_widget(self.p_card_title)
        p_info.add_widget(self.p_card_sub)

        btn_open_prizes = RoundBtn(text="Открыть", btn_color=(0.22, 0.24, 0.28, 1), radius=15, font_size="13sp", bold=True, size_hint_x=0.32)
        btn_open_prizes.bind(on_press=self.open_prizes_menu)

        prize_card.add_widget(choc_icon)
        prize_card.add_widget(p_info)
        prize_card.add_widget(btn_open_prizes)
        self.friends_view.add_widget(prize_card)
    def _get_difficulty(self):
        if self.xp >= 600:
            return 3, "III (Мастер)"
        if self.xp >= 200:
            return 2, "II (Продвинутый)"
        return 1, "I (Базовый)"

    def apply_theme_colors(self):
        th = THEMES[self.current_theme]
        self.bg_layer.redraw()
        for c in self.all_cards:
            c.redraw()
        for qc in self.cards:
            qc.apply_theme()

        self.title_lbl.color = th["text"]
        self.sub_xp_lbl.color = th["subtext"]
        self.diff_lbl.color = th["text"]
        self.status_lbl.color = th["subtext"]

        self.btn_reroll.btn_color = th["pill_idle"]
        self.btn_reroll.color = th["text"]
        self.btn_reroll.redraw()

        self.let_title_lbl.color = th["subtext"]
        self.av_title_lbl.color = th["subtext"]
        self.th_title_lbl.color = th["subtext"]
        self.profile_stats_lbl.color = th["text"]
        self.name_input.foreground_color = th["text"]
        self.input_box.redraw()
        self.btn_save_name.btn_color = th["accent"]
        self.btn_save_name.redraw()

        self.share_title_lbl.color = th["text"]
        self.share_preview_lbl.color = th["text"]
        self.btn_copy.btn_color = th["accent"]
        self.btn_copy.redraw()

        self.fr_title_lbl.color = th["text"]
        self.fr_list_lbl.color = th["text"]
        self.fr_input.foreground_color = th["text"]
        self.fr_input_box.redraw()
        self.btn_add_fr.btn_color = th["accent"]
        self.btn_add_fr.redraw()
        self.btn_invite.btn_color = th["accent"]
        self.btn_invite.redraw()
        self.p_card_title.color = th["text"]
        self.p_card_sub.color = th["subtext"]

        av_col = ICON_PALETTE.get(self.avatar_icon, th["accent"])
        for icon_w, let_w in [(self.header_icon_av, self.header_let_av), (self.prof_icon_av, self.prof_let_av)]:
            if self.avatar_mode == "LETTER":
                icon_w.opacity = 0
                let_w.opacity = 1
                let_w.set_data(self.avatar_letter, th["accent"])
            else:
                let_w.opacity = 0
                icon_w.opacity = 1
                icon_w.icon_type = self.avatar_icon
                icon_w.icon_color = av_col
                icon_w.redraw()

        self._draw_bar()
        self.show_tab(self.active_tab)

    def change_theme(self, theme_name):
        self.current_theme = theme_name
        self._save_data()
        self.apply_theme_colors()

    def set_letter_avatar(self, letter):
        self.avatar_mode = "LETTER"
        self.avatar_letter = letter
        self._save_data()
        self.apply_theme_colors()

    def set_icon_avatar(self, icon_code):
        self.avatar_mode = "ICON"
        self.avatar_icon = icon_code
        self._save_data()
        self.apply_theme_colors()

    def show_tab(self, tab):
        self.active_tab = tab
        self.screen_area.clear_widgets()
        th = THEMES[self.current_theme]

        self.nav_walk_btn.set_active(tab == "WALK", th)
        self.nav_prof_btn.set_active(tab == "PROFILE", th)
        self.nav_share_btn.set_active(tab == "SHARE", th)
        self.nav_friends_btn.set_active(tab == "FRIENDS", th)

        if tab == "WALK":
            self.screen_area.add_widget(self.walk_view)
        elif tab == "PROFILE":
            self._refresh_profile_tab()
            self.screen_area.add_widget(self.profile_view)
        elif tab == "SHARE":
            self._refresh_share_tab()
            self.screen_area.add_widget(self.share_view)
        else:
            self._refresh_friends_tab()
            self.screen_area.add_widget(self.friends_view)

    def _load_data(self):
        if os.path.exists(self.save_file):
            try:
                with open(self.save_file, "r", encoding="utf-8") as f:
                    d = json.load(f)
                    self.user_name = d.get("user_name", "Путешественник")
                    self.avatar_mode = d.get("avatar_mode", "LETTER")
                    self.avatar_letter = d.get("avatar_letter", "П")
                    self.avatar_icon = d.get("avatar_icon", "STAR")
                    if d.get("theme") in THEMES:
                        self.current_theme = d["theme"]
                    self.xp = int(d.get("xp", 0))
                    self.walks_done = int(d.get("walks_done", 0))
                    self.missions_done = int(d.get("missions_done", 0))
                    self.photos_done = int(d.get("photos_done", 0))
                    if isinstance(d.get("friends"), list):
                        self.friends = d["friends"]
            except Exception:
                pass

    def _save_data(self):
        try:
            with open(self.save_file, "w", encoding="utf-8") as f:
                json.dump({
                    "user_name": self.user_name,
                    "avatar_mode": self.avatar_mode,
                    "avatar_letter": self.avatar_letter,
                    "avatar_icon": self.avatar_icon,
                    "theme": self.current_theme,
                    "xp": self.xp,
                    "walks_done": self.walks_done,
                    "missions_done": self.missions_done,
                    "photos_done": self.photos_done,
                    "friends": self.friends
                }, f)
        except Exception:
            pass
    def save_user_name(self, *args):
        clean = self.name_input.text.strip()
        if clean:
            self.user_name = clean[:20]
            self.avatar_letter = self.user_name[0].upper()
            self._save_data()
            self.apply_theme_colors()

    def _get_rank(self):
        title = RANKS[0][1]
        c_min = 0
        n_min = None
        for idx, (req, t) in enumerate(RANKS):
            if self.xp >= req:
                title = t
                c_min = req
                n_min = RANKS[idx + 1][0] if idx + 1 < len(RANKS) else None
        return title, c_min, n_min

    def _draw_bar(self, *args):
        w = self.prog_bar
        w.canvas.clear()
        th = THEMES[self.current_theme]
        _, c_min, n_min = self._get_rank()
        ratio = 1.0 if n_min is None else max(0.05, min(1.0, (self.xp - c_min) / float(max(1, n_min - c_min))))
        with w.canvas:
            Color(*th["pill_idle"])
            RoundedRectangle(pos=w.pos, size=w.size, radius=[dp(6)])
            Color(*th["accent"])
            RoundedRectangle(pos=w.pos, size=(w.width * ratio, w.height), radius=[dp(6)])

    def _refresh_header(self):
        title, _, n_min = self._get_rank()
        _, diff_name = self._get_difficulty()
        self.title_lbl.text = f"{self.user_name} • {title}"
        self.sub_xp_lbl.text = f"{self.xp} XP" if n_min is None else f"{self.xp} / {n_min} XP до следующего ранга"
        self.diff_lbl.text = f"Сложность: {diff_name}"
        self._draw_bar()

    def _refresh_profile_tab(self):
        title, _, _ = self._get_rank()
        _, diff_name = self._get_difficulty()
        self.profile_stats_lbl.text = (
            f"Ранг: {title}  |  Сложность: {diff_name}\n"
            f"Опыт: {self.xp} XP  |  Прогулок: {self.walks_done}\n"
            f"Заданий: {self.missions_done}  |  Фото-находок: {self.photos_done}"
        )

    def _refresh_share_tab(self):
        title, _, _ = self._get_rank()
        self.share_preview_lbl.text = (
            f"Я исследую город в UrbanExplorer!\n"
            f"Имя: {self.user_name}\n"
            f"Ранг: {title} ({self.xp} XP)\n"
            f"Прогулок: {self.walks_done} | Заданий: {self.missions_done}"
        )

    def _refresh_friends_tab(self):
        lines = [f"1. {self.user_name} (Вы) — {self.xp} XP"]
        for idx, fr in enumerate(self.friends[:4], start=2):
            f_xp = max(0, self.xp + (idx * 35 - 50))
            lines.append(f"{idx}. {fr} — {f_xp} XP")
        self.fr_list_lbl.text = "Таблица участников челленджа:\n\n" + "\n".join(lines)

    def add_friend(self, *args):
        name = self.fr_input.text.strip()
        if name and name not in self.friends:
            self.friends.append(name[:18])
            self.fr_input.text = ""
            self._save_data()
            self._refresh_friends_tab()

    def copy_invite_code(self, *args):
        code = f"QUEST-{self.user_name[:4].upper()}-{100 + self.xp % 899}"
        Clipboard.copy(f"Присоединяйся ко мне в UrbanExplorer! Код комнаты: {code}")
        self.fr_list_lbl.text += f"\n\nКод {code} скопирован в буфер!"

    def open_prizes_menu(self, *args):
        popup = PrizesPopup(friends_list=self.friends, current_user=self.user_name)
        popup.open()

    def copy_share_text(self, *args):
        Clipboard.copy(self.share_preview_lbl.text)
        self.share_feedback.text = "Текст скопирован в буфер обмена!"

    def save_postcard(self, *args):
        save_dir = "/sdcard/Pictures" if os.path.exists("/sdcard/Pictures") else "."
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(save_dir, f"urbanquest_card_{stamp}.png")
        self.root.export_to_png(path)
        self.share_feedback.text = "Открытка сохранена в галерею!"

    def _tick(self, dt):
        self.elapsed_sec += 1
        m = self.elapsed_sec // 60
        s = self.elapsed_sec % 60
        self.timer_lbl.text = f"{m:02d}:{s:02d}"

    def start_new_walk(self):
        self.missions_box.clear_widgets()
        self.cards.clear()
        self.elapsed_sec = 0
        self.walk_start_ts = time.time()
        self.walk_rewarded = False
        self.timer_lbl.text = "00:00"

        diff_lvl, diff_name = self._get_difficulty()
        pool = list(QUEST_DB[diff_lvl])
        random.shuffle(pool)

        chosen = list()
        used_icons = set()
        for icon_t, q_text, rule in pool:
            if icon_t not in used_icons:
                chosen.append((icon_t, q_text, rule))
                used_icons.add(icon_t)
            if len(chosen) == 3:
                break

        for icon_t, q_text, rule in chosen:
            card = QuestCardWidget(app_ref=self, icon_type=icon_t, text=q_text, check_rule=rule, on_press_submit=self.open_verify_dialog)
            self.cards.append(card)
            self.missions_box.add_widget(card)

        self._refresh_header()
        self.status_lbl.text = f"Маршрут уровня «{diff_name}» запущен!"

    def open_verify_dialog(self, card):
        if card.verified:
            self.status_lbl.text = "Это задание уже выполнено"
            return

        box = BoxLayout(orientation="vertical", padding=dp(14), spacing=dp(10))
        lbl = Label(text=f"{card.quest_text}\n\nВыберите способ подтверждения:", font_size="14sp", halign="center", size_hint_y=0.44)
        lbl.bind(size=lambda i, v: setattr(i, "text_size", (v[0], None)))

        btn_photo = RoundBtn(text="Открыть фото-объектив (+60 XP)", btn_color=(0.18, 0.50, 0.96, 1), radius=15, bold=True, size_hint_y=0.28)
        wait = max(0, self.min_walk_sec - self.elapsed_sec)
        t_text = "Подтвердить по времени (+40 XP)" if wait == 0 else f"По времени (через {wait} сек)"
        btn_time = RoundBtn(text=t_text, btn_color=(0.14, 0.72, 0.45, 1) if wait == 0 else (0.5, 0.54, 0.62, 1), radius=15, bold=True, size_hint_y=0.28)

        box.add_widget(lbl)
        box.add_widget(btn_photo)
        box.add_widget(btn_time)
        popup = Popup(title="Проверка задания", content=box, size_hint=(0.88, 0.44))

        def by_time(*a):
            if self.elapsed_sec < self.min_walk_sec:
                self.status_lbl.text = f"Подождите ещё {self.min_walk_sec - self.elapsed_sec} сек прогулки"
                return
            card.set_done(with_photo=False)
            self.status_lbl.text = "Задание принято! Награда ждёт на финише"
            popup.dismiss()

        def by_photo(*a):
            popup.dismiss()
            lens = PhotoLensPopup(
                check_rule=card.check_rule,
                walk_start_ts=self.walk_start_ts,
                on_photo_confirmed=lambda path: self._on_lens_done(card)
            )
            lens.open()

        btn_time.bind(on_press=by_time)
        btn_photo.bind(on_press=by_photo)
        popup.open()

    def _on_lens_done(self, card):
        card.set_done(with_photo=True)
        self.status_lbl.text = "Живой кадр подтверждён! +60 XP зачислится на финише"

    def finish_walk(self, *args):
        if self.walk_rewarded:
            self.status_lbl.text = "Награда за эту прогулку уже получена!"
            return

        done = [c for c in self.cards if c.verified]
        if not done:
            self.status_lbl.text = "Выполните хотя бы одно задание маршрута"
            return

        diff_lvl, _ = self._get_difficulty()
        earned = sum((60 if c.has_photo else 40) * diff_lvl for c in done)
        if len(done) == 3:
            earned += 50 * diff_lvl

        self.xp += earned
        self.walks_done += 1
        self.missions_done += len(done)
        self.photos_done += sum(1 for c in done if c.has_photo)
        self.walk_rewarded = True

        self._save_data()
        self._refresh_header()
        self.status_lbl.text = f"Прогулка завершена! Зачислено +{earned} XP"

if __name__ == "__main__":
    UrbanExplorerApp().run()
