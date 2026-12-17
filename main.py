import json
import random
import time
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.metrics import dp
from kivy.core.window import Window
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.widget import Widget

APP_DIR = Path(__file__).resolve().parent
DATA_FILE = APP_DIR / "cart3r_data.json"

DEFAULT_DATA = {
    "loadouts": [],
    "notes": "",
    "sessions": [],
    "settings": {"player_name": "Operator"}
}

class OpsApp(App):
    def build(self):
        self.title = "CART3R OPS ASSISTANT"
        Window.clearcolor = (0.025, 0.025, 0.032, 1)
        self.data = self.load_data()
        self.aim_start = None
        self.aim_event = None
        self.aim_waiting = False

        outer = BoxLayout(orientation="vertical", padding=dp(10), spacing=dp(8))
        header = BoxLayout(orientation="vertical", size_hint_y=None, height=dp(68), spacing=dp(2))
        header.add_widget(Label(
            text="[b]CART3R OPS ASSISTANT[/b]",
            markup=True, font_size="21sp", color=(1, .22, .32, 1)))
        header.add_widget(Label(
            text="OPERATIONS COMPANION  •  OFFLINE",
            font_size="10sp", color=(.62, .62, .66, 1)))
        outer.add_widget(header)

        self.scroll = ScrollView(do_scroll_x=False, bar_width=dp(3))
        self.content = BoxLayout(orientation="vertical", padding=(dp(2), dp(4)),
                                 spacing=dp(9), size_hint_y=None)
        self.content.bind(minimum_height=self.content.setter("height"))
        self.scroll.add_widget(self.content)
        outer.add_widget(self.scroll)

        nav = GridLayout(cols=3, spacing=dp(5), size_hint_y=None, height=dp(108))
        for title, callback in [
            ("HOME", self.show_home),
            ("LOADOUT", self.show_loadouts),
            ("WEAPONS", self.show_weapons),
            ("SENSITIVITY", self.show_sensitivity),
            ("AIM TRAINER", self.show_aim),
            ("NOTES", self.show_notes),
            ("STATISTICS", self.show_statistics),
            ("SETTINGS", self.show_settings),
            ("ABOUT", self.show_about),
        ]:
            nav.add_widget(self.button(title, callback, height=34, font_size=11))
        outer.add_widget(nav)
        self.show_home()
        return outer

    def load_data(self):
        try:
            if DATA_FILE.exists():
                loaded = json.loads(DATA_FILE.read_text(encoding="utf-8"))
                merged = dict(DEFAULT_DATA)
                merged.update(loaded)
                return merged
        except (OSError, json.JSONDecodeError):
            pass
        return json.loads(json.dumps(DEFAULT_DATA))

    def save_data(self):
        DATA_FILE.write_text(
            json.dumps(self.data, ensure_ascii=False, indent=2),
            encoding="utf-8"
        )

    def heading(self, text, detail=None):
        self.content.add_widget(Label(
            text=f"[b][color=ff5264]{text}[/color][/b]",
            markup=True, font_size="19sp", size_hint_y=None,
            height=dp(42), halign="left", valign="middle"))
        if detail:
            self.content.add_widget(Label(
                text=detail, color=(.72, .72, .76, 1),
                font_size="12sp", size_hint_y=None,
                height=dp(42), halign="left", valign="top"))

    def button(self, text, callback, height=48, font_size=14):
        b = Button(
            text=text, size_hint_y=None, height=dp(height),
            font_size=f"{font_size}sp", bold=True,
            background_normal="", background_down="",
            background_color=(.34, .045, .095, 1),
            color=(1, 1, 1, 1)
        )
        b.bind(on_release=lambda *_: callback())
        return b

    def field(self, hint, text="", multiline=False, input_filter=None, height=46):
        return TextInput(
            hint_text=hint, text=text, multiline=multiline,
            input_filter=input_filter, size_hint_y=None, height=dp(height),
            padding=(dp(10), dp(10)), font_size="14sp",
            background_normal="", background_active="",
            background_color=(.12, .12, .14, 1),
            foreground_color=(1, 1, 1, 1),
            hint_text_color=(.58, .58, .62, 1),
            cursor_color=(1, .25, .35, 1)
        )

    def info(self, text, height=64):
        self.content.add_widget(Label(
            text=text, size_hint_y=None, height=dp(height),
            color=(.82, .82, .85, 1), font_size="13sp",
            halign="left", valign="middle"))

    def clear(self):
        self.content.clear_widgets()
        self.scroll.scroll_y = 1

    def show_home(self):
        self.clear()
        self.heading("DASHBOARD", "Selamat datang. Semua fitur utama tersedia melalui menu bawah.")
        sessions = len(self.data.get("sessions", []))
        loads = len(self.data.get("loadouts", []))
        self.info(f"LOADOUT TERSIMPAN: {loads}       SESI LATIHAN: {sessions}", 45)
        self.content.add_widget(self.button("BUAT LOADOUT BARU", self.show_loadout_editor))
        self.content.add_widget(self.button("MULAI AIM TRAINER OFFLINE", self.show_aim))
        self.content.add_widget(self.button("HITUNG SENSITIVITAS", self.show_sensitivity))
        self.content.add_widget(self.button("BUKA STATISTIK LATIHAN", self.show_statistics))
        self.info("Aplikasi pendamping offline. Tidak terhubung ke game, tidak membaca layar, dan tidak mengubah input atau file game.", 78)

    def show_loadouts(self):
        self.clear()
        self.heading("OPERATIONS LOADOUT", "Simpan rencana perlengkapan secara manual. Terapkan sendiri di dalam game.")
        self.content.add_widget(self.button("+ TAMBAH LOADOUT", self.show_loadout_editor))
        loads = self.data.get("loadouts", [])
        if not loads:
            self.info("Belum ada loadout. Tekan TAMBAH LOADOUT untuk membuat yang pertama.")
        for index, item in enumerate(loads):
            title = item.get("name", "Loadout")
            desc = f"{item.get('weapon','-')}  •  {item.get('role','-')}\\n{item.get('notes','')}"
            self.info(f"[b]{title}[/b]\\n{desc}", 76)
            self.content.add_widget(self.button(
                f"HAPUS: {title}", lambda i=index: self.delete_loadout(i), height=38, font_size=11))

    def show_loadout_editor(self):
        self.clear()
        self.heading("NEW LOADOUT", "Buat catatan konfigurasi yang ingin dicoba.")
        name = self.field("Nama loadout")
        weapon = self.field("Nama senjata")
        role = Spinner(text="Peran: fleksibel", values=[
            "Peran: fleksibel", "Peran: assault", "Peran: support",
            "Peran: recon", "Peran: engineer"
        ], size_hint_y=None, height=dp(46))
        notes = self.field("Catatan attachment / strategi", multiline=True, height=110)
        for widget in (name, weapon, role, notes):
            self.content.add_widget(widget)
        status = Label(text="", size_hint_y=None, height=dp(30), color=(.5, 1, .65, 1))
        self.content.add_widget(status)

        def save():
            if not name.text.strip() or not weapon.text.strip():
                status.text = "Isi nama loadout dan senjata terlebih dahulu."
                return
            self.data.setdefault("loadouts", []).append({
                "name": name.text.strip(),
                "weapon": weapon.text.strip(),
                "role": role.text.replace("Peran: ", ""),
                "notes": notes.text.strip()
            })
            self.save_data()
            self.show_loadouts()
        self.content.add_widget(self.button("SIMPAN LOADOUT", save))
        self.content.add_widget(self.button("KEMBALI", self.show_loadouts))

    def delete_loadout(self, index):
        try:
            self.data["loadouts"].pop(index)
            self.save_data()
        finally:
            self.show_loadouts()

    def show_weapons(self):
        self.clear()
        self.heading("WEAPON DATABASE", "Catatan senjata pribadi. Data di bawah adalah kolom kosong yang dapat kamu isi, bukan statistik resmi game.")
        self.info("Gunakan data yang kamu verifikasi sendiri dari versi game yang sedang dimainkan.", 55)
        self.content.add_widget(self.button("TAMBAH CATATAN SENJATA", self.show_loadout_editor))
        self.info(f"Jumlah catatan loadout/senjata: {len(self.data.get('loadouts', []))}", 40)
        for item in self.data.get("loadouts", []):
            self.info(f"{item.get('weapon','-')} — {item.get('role','-')}\\n{item.get('notes','')}", 70)

    def show_sensitivity(self):
        self.clear()
        self.heading("SENSITIVITY CALCULATOR", "Kalkulator referensi untuk mencatat variasi nilai latihan. Bukan rekomendasi resmi game.")
        source = self.field("Sensitivitas dasar (1–300)", "100", input_filter="int")
        multiplier = Spinner(text="Pengali 1.0x", values=[
            "Pengali 0.5x", "Pengali 0.8x", "Pengali 1.0x",
            "Pengali 1.2x", "Pengali 1.5x", "Pengali 2.0x"
        ], size_hint_y=None, height=dp(46))
        result = Label(text="Hasil akan muncul di sini.", size_hint_y=None,
                       height=dp(65), color=(1, .45, .52, 1))
        self.content.add_widget(source)
        self.content.add_widget(multiplier)
        self.content.add_widget(result)

        def calculate():
            try:
                value = int(source.text)
                if not 1 <= value <= 300:
                    raise ValueError
                factor = float(multiplier.text.split()[1][:-1])
                result.text = f"Nilai dasar: {value}\\nNilai hasil: {min(300, max(1, round(value * factor)))}"
            except (ValueError, IndexError):
                result.text = "Masukkan angka antara 1 dan 300."
        self.content.add_widget(self.button("HITUNG", calculate))
        self.content.add_widget(self.button("KEMBALI", self.show_home))

    def show_aim(self):
        self.clear()
        self.heading("OFFLINE AIM TRAINER", "Latihan refleks sederhana di dalam aplikasi ini. Tidak mengontrol game.")
        self.aim_result = Label(text="Tekan MULAI, tunggu target muncul, lalu ketuk TARGET secepat mungkin.",
                                size_hint_y=None, height=dp(90), color=(.85, .85, .88, 1))
        self.content.add_widget(self.aim_result)
        self.content.add_widget(self.button("MULAI LATIHAN", self.start_aim))
        self.content.add_widget(self.button("TARGET", self.hit_target, height=72))
        self.content.add_widget(self.button("BATALKAN", self.cancel_aim))
        self.content.add_widget(self.button("KEMBALI", self.show_home))

    def start_aim(self):
        self.cancel_aim()
        self.aim_waiting = False
        self.aim_start = None
        self.aim_result.text = "Bersiap... target akan muncul secara acak."
        delay = random.uniform(1.2, 3.5)
        self.aim_event = Clock.schedule_once(self.show_target, delay)

    def show_target(self, _dt):
        self.aim_waiting = True
        self.aim_start = time.monotonic()
        self.aim_result.text = "TARGET MUNCUL! KETUK TOMBOL TARGET SEKARANG!"

    def hit_target(self):
        if not self.aim_waiting or self.aim_start is None:
            self.aim_result.text = "Belum ada target. Tekan MULAI LATIHAN."
            return
        ms = round((time.monotonic() - self.aim_start) * 1000)
        self.aim_waiting = False
        self.aim_start = None
        self.data.setdefault("sessions", []).append({
            "reaction_ms": ms, "timestamp": int(time.time())
        })
        self.save_data()
        self.aim_result.text = f"TARGET HIT!\\nWaktu reaksi: {ms} ms. Tekan MULAI untuk mencoba lagi."

    def cancel_aim(self):
        if self.aim_event is not None:
            self.aim_event.cancel()
            self.aim_event = None
        self.aim_waiting = False
        self.aim_start = None
        if hasattr(self, "aim_result"):
            self.aim_result.text = "Latihan dibatalkan atau belum dimulai."

    def show_notes(self):
        self.clear()
        self.heading("TACTICAL NOTES", "Catatan disimpan secara lokal di perangkat.")
        notes = self.field("Tulis strategi, checklist, atau catatan latihan...", 
                           self.data.get("notes", ""), multiline=True, height=230)
        self.content.add_widget(notes)
        status = Label(text="", size_hint_y=None, height=dp(32), color=(.5, 1, .65, 1))
        self.content.add_widget(status)
        def save():
            self.data["notes"] = notes.text
            self.save_data()
            status.text = "Catatan berhasil disimpan."
        self.content.add_widget(self.button("SIMPAN CATATAN", save))

    def show_statistics(self):
        self.clear()
        self.heading("TRAINING STATISTICS", "Ringkasan hasil aim trainer offline.")
        sessions = self.data.get("sessions", [])
        if not sessions:
            self.info("Belum ada sesi latihan. Selesaikan Aim Trainer untuk mengumpulkan data.")
            return
        times = [int(s.get("reaction_ms", 0)) for s in sessions]
        average = round(sum(times) / len(times))
        best = min(times)
        self.info(f"TOTAL LATIHAN: {len(times)}\\nRATA-RATA REAKSI: {average} ms\\nREAKSI TERCEPAT: {best} ms", 125)
        self.content.add_widget(self.button("HAPUS STATISTIK", self.clear_statistics))

    def clear_statistics(self):
        self.data["sessions"] = []
        self.save_data()
        self.show_statistics()

    def show_settings(self):
        self.clear()
        self.heading("SETTINGS", "Pengaturan sederhana aplikasi.")
        player = self.field("Nama operator", self.data.get("settings", {}).get("player_name", "Operator"))
        self.content.add_widget(player)
        status = Label(text="", size_hint_y=None, height=dp(30))
        self.content.add_widget(status)
        def save():
            self.data.setdefault("settings", {})["player_name"] = player.text.strip() or "Operator"
            self.save_data()
            status.text = "Pengaturan disimpan."
        self.content.add_widget(self.button("SIMPAN PENGATURAN", save))
        self.content.add_widget(self.button("RESET SEMUA DATA", self.reset_data))

    def reset_data(self):
        self.data = json.loads(json.dumps(DEFAULT_DATA))
        self.save_data()
        self.show_settings()

    def show_about(self):
        self.clear()
        self.heading("ABOUT CART3R OPS")
        self.info("CART3R OPS ASSISTANT\\nVersi 1.1.0\\nPython + Kivy\\nMode: Offline companion", 105)
        self.info("Aplikasi ini tidak terhubung ke Delta Force Mobile, tidak membaca layar game, tidak mengotomatisasi permainan, dan tidak memodifikasi memori, file, atau jaringan game.", 110)
        self.content.add_widget(self.button("KEMBALI KE HOME", self.show_home))

if __name__ == "__main__":
    OpsApp().run()
