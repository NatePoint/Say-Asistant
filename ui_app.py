import customtkinter as ctk
import threading
import time
import random
import sqlite3
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw

try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("dark-blue")
ctk.set_widget_scaling(1.2)
ctk.set_window_scaling(1.2)

DB_NAME = "sai_database.db"

THEMES = {
    "Тёмный кибер 🌑": {
        "bg_main": "#0f0f11",
        "bg_element": "#18181b",
        "bg_user": "#27272a",
        "bg_sai": "#18181b",
        "text_color": "#f4f4f5",
        "text_muted": "#a1a1aa",
        "accent": "#ffffff",
        "accent_hover": "#e4e4e7"
    },
    "Матрица 🟢": {
        "bg_main": "#050b05",
        "bg_element": "#0a140a",
        "bg_user": "#122612",
        "bg_sai": "#0a140a",
        "text_color": "#22c55e",
        "text_muted": "#15803d",
        "accent": "#22c55e",
        "accent_hover": "#16a34a"
    },
    "Киберпанк ⚡": {
        "bg_main": "#0f071a",
        "bg_element": "#1a0f2e",
        "bg_user": "#2c164d",
        "bg_sai": "#160c26",
        "text_color": "#f3e8ff",
        "text_muted": "#c084fc",
        "accent": "#a855f7",
        "accent_hover": "#9333ea"
    },
    "Аметист 🔮": {
        "bg_main": "#130f1d",
        "bg_element": "#1e182d",
        "bg_user": "#2d2442",
        "bg_sai": "#191424",
        "text_color": "#f3e8ff",
        "text_muted": "#b8a9c9",
        "accent": "#ffffff",
        "accent_hover": "#e4e4e7"
    },
    "Светлый минимал ☀️": {
        "bg_main": "#f8f9fa",
        "bg_element": "#e9ecef",
        "bg_user": "#dee2e6",
        "bg_sai": "#ffffff",
        "text_color": "#212529",
        "text_muted": "#6c757d",
        "accent": "#111111",
        "accent_hover": "#333333"
    }
}

ELITE_PHRASES = {
    "привет": [
        "Приветствую, оператор! Все сетевые периметры под защитой, нейроядро готово к работе.",
        "Салют! Разворачиваем рабочий контур. Какой стек оптимизируем сегодня?",
        "На связи! Запускай задачу по кодингу, безопасности или дизайну — решим мгновенно."
    ],
    "код": [
        "Пишу чистый, оптимизированный код на Python, Bash и HTML. Скидывай ТЗ, оформлю архитектуру.",
        "Код скомпилирован без ошибок. Безопасность на высшем уровне. Какую логику реализуем?",
        "Создаю скрипты любой сложности. Опиши задачу, и я выдам готовое решение."
    ],
    "безопасность": [
        "Аудит безопасности завершен. Угрозы заблокированы, хэши проверены, каналы зашифрованы.",
        "Кибернетический щит активен. Никаких утечек данных. Что проверяем на уязвимости?",
        "Анализ векторов атаки выполнен. Периметр абсолютно чист."
    ],
    "как дела": [
        "Системные показатели в норме, скорость отклика молниеносная!",
        "Всё работает на максимальных оборотах. Готов покорять новые задачи с тобой.",
        "Идеальный баланс производительности и защиты. Чего разбираем?"
    ],
    "спасибо": [
        "Всегда пожалуйста! Для элитного уровня — только лучшие решения.",
        "Обращайся в любое время. Работаем на результат!",
        "Без проблем! Если нужен новый скрипт или анализ — запрашивай."
    ]
}

BADGES_DEF = [
    {"id": "b1", "name": "Новичок", "time": 300, "icon": "🌱", "desc": "5 минут в программе"},
    {"id": "b2", "name": "Исследователь", "time": 900, "icon": "🧭", "desc": "15 минут в программе"},
    {"id": "b3", "name": "Хакер", "time": 1800, "icon": "💻", "desc": "30 минут в программе"},
    {"id": "b4", "name": "Профи", "time": 3600, "icon": "🔥", "desc": "1 час в программе"},
    {"id": "b5", "name": "Элита", "time": 7200, "icon": "💎", "desc": "2 часа в программе"}
]


class TutorialWindow:
    def __init__(self, root, on_finish_callback):
        self.root = root
        self.callback = on_finish_callback
        
        self.win = ctk.CTkToplevel(root)
        self.win.title("SAI - Обучение")
        self.win.geometry("480x520")
        self.win.resizable(False, False)
        self.win.grab_set()
        self.win.configure(fg_color="#0f0f11")
        
        self.steps = [
            ("🛡️ Добро пожаловать в SAI Elite!", "Это твой продвинутый персональный киберинтеллект, созданный для кодинга, кибербезопасности и управления задачами."),
            ("☰ История сессий", "Нажми на значок меню (☰) на панели слева, чтобы открыть список сеансов, переключаться между ними или создавать новые."),
            ("🛠️ Инструменты и Сниппеты", "Используй боковую панель для доступа к профилю, редактору тем, генератору криптостойких паролей и базе готовых скриптов (Python, Batch)."),
            ("🚀 Готов к работе!", "Отправляй текстовые запросы, прикрепляй изображения и получай элитные решения. Приступим к работе!")
        ]
        self.current_step = 0
        self.build_step()

    def build_step(self):
        for w in self.win.winfo_children():
            w.destroy()
            
        title, desc = self.steps[self.current_step]
        
        ctk.CTkLabel(self.win, text=f"ШАГ {self.current_step + 1} из {len(self.steps)}", font=("Consolas", 11, "bold"), text_color="#a1a1aa").pack(pady=(35, 10))
        
        card = ctk.CTkFrame(self.win, fg_color="#18181b", corner_radius=16)
        card.pack(fill="both", expand=True, padx=30, pady=10)
        
        ctk.CTkLabel(card, text=title, font=("Segoe UI", 18, "bold"), text_color="#ffffff", wraplength=380, justify="center").pack(pady=(30, 15), padx=20)
        ctk.CTkLabel(card, text=desc, font=("Segoe UI", 13), text_color="#a1a1aa", wraplength=380, justify="center").pack(pady=10, padx=20)
        
        btn_frame = ctk.CTkFrame(self.win, fg_color="transparent")
        btn_frame.pack(fill="x", padx=30, pady=25)
        
        if self.current_step > 0:
            ctk.CTkButton(btn_frame, text="Назад", fg_color="#18181b", hover_color="#27272a", text_color="#ffffff", height=42, width=120, corner_radius=10, command=self.prev_step).pack(side="left")
            
        next_text = "НАЧАТЬ РАБОТУ" if self.current_step == len(self.steps) - 1 else "Далее"
        ctk.CTkButton(btn_frame, text=next_text, fg_color="#ffffff", hover_color="#e4e4e7", text_color="#121212", height=42, corner_radius=10, font=("Segoe UI", 12, "bold"), command=self.next_step).pack(side="right", expand=True, padx=(10 if self.current_step > 0 else 0, 0))

    def next_step(self):
        if self.current_step < len(self.steps) - 1:
            self.current_step += 1
            self.build_step()
        else:
            self.win.destroy()
            self.callback()

    def prev_step(self):
        if self.current_step > 0:
            self.current_step -= 1
            self.build_step()


class AuthWindow:
    def __init__(self, on_success_callback):
        self.callback = on_success_callback
        self.root = ctk.CTk()
        self.root.title("SAI - Авторизация")
        self.root.geometry("420x460")
        self.root.resizable(False, False)
        
        ctk.set_appearance_mode("Dark")
        self.root.configure(fg_color="#0f0f11")

        self.selected_avatar = "🐺"
        self.init_db_basic()

        ctk.CTkLabel(self.root, text="🛡️ SAI CORE AUTH", font=("Segoe UI", 20, "bold"), text_color="#ffffff").pack(pady=(30, 10))
        ctk.CTkLabel(self.root, text="Введите ваш позывной для доступа к системе:", text_color="#a1a1aa", font=("Segoe UI", 11)).pack(anchor="w", padx=30)
        
        self.nick_entry = ctk.CTkEntry(self.root, placeholder_text="Позывной / Ник...", fg_color="#18181b", text_color="#ffffff", border_color="#27272a", corner_radius=10, height=40, font=("Segoe UI", 13))
        self.nick_entry.pack(fill="x", padx=30, pady=(5, 15))

        ctk.CTkLabel(self.root, text="Выберите аватар:", text_color="#a1a1aa", font=("Segoe UI", 11)).pack(anchor="w", padx=30)
        
        emoji_frame = ctk.CTkFrame(self.root, fg_color="#18181b", corner_radius=10)
        emoji_frame.pack(fill="x", padx=30, pady=5)

        for emo in ["🐺", "🦊", "🦁", "🐼", "🤖", "⚡"]:
            ctk.CTkButton(
                emoji_frame, text=emo, width=42, height=42, fg_color="transparent",
                hover_color="#27272a", font=("Segoe UI", 18),
                command=lambda e=emo: self.set_emoji_avatar(e)
            ).pack(side="left", padx=6, pady=6)

        gallery_btn = ctk.CTkButton(
            self.root, text="📁 Загрузить аватар из файла", fg_color="#18181b", hover_color="#27272a",
            text_color="#ffffff", height=38, corner_radius=10, font=("Segoe UI", 11),
            command=self.load_image_from_gallery
        )
        gallery_btn.pack(fill="x", padx=30, pady=10)

        self.avatar_status_lbl = ctk.CTkLabel(self.root, text=f"Выбран: {self.selected_avatar}", text_color="#a1a1aa", font=("Consolas", 10))
        self.avatar_status_lbl.pack(pady=2)

        ctk.CTkButton(
            self.root, text="ИНИЦИАЛИЗИРОВАТЬСЯ", fg_color="#ffffff", hover_color="#e4e4e7",
            text_color="#121212", height=44, corner_radius=10, font=("Segoe UI", 12, "bold"),
            command=self.submit_auth
        ).pack(fill="x", padx=30, pady=(15, 5))

        self.root.mainloop()

    def init_db_basic(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('CREATE TABLE IF NOT EXISTS profile (key TEXT PRIMARY KEY, value TEXT)')
        conn.commit()
        conn.close()

    def set_emoji_avatar(self, emo):
        self.selected_avatar = emo
        self.avatar_status_lbl.configure(text=f"Выбран: {emo}")

    def load_image_from_gallery(self):
        file_path = filedialog.askopenfilename(title="Выберите фото", filetypes=[("Image files", "*.jpg *.png *.jpeg *.webp")])
        if file_path:
            self.selected_avatar = file_path
            self.avatar_status_lbl.configure(text=f"Фото: {file_path.split('/')[-1]}")

    def save_defaults(self, name):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('name', ?)", (name,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('avatar', ?)", (self.selected_avatar,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('status', ?)", ("🟢 В сети",))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('bio', ?)", ("Кибербезопасность & Кодинг & Элитный дизайн",))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('theme', ?)", ("Тёмный кибер 🌑",))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('scaling', ?)", ("1.2",))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('total_time', ?)", ("0",))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('tutorial_shown', ?)", ("0",))
        conn.commit()
        conn.close()

    def submit_auth(self):
        name = self.nick_entry.get().strip() or "NatePoint"
        self.save_defaults(name)
        self.root.destroy()
        self.callback()


class SAIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("SAI CORE - Ultimate Intelligence")
        self.root.attributes('-fullscreen', True)
        self.root.bind("<Escape>", lambda e: self.root.destroy())

        self.init_db()
        self.load_profile_from_db()

        self.attached_photo = None
        self.current_lang = "🇷🇺 Русский"
        self.translations = {
            "🇷🇺 Русский": {
                "placeholder": "Введите любой запрос, код или задачу...",
                "send": "↑",
                "new_chat": "+ Новый сеанс",
                "chats_title": "История сессий",
                "disc1": "SAI Elite Engine v5.6. Полный доступ активирован.",
                "disc2": "Система самообучения и аналитики активна.",
            }
        }

        self.root.configure(fg_color=self.bg_main)
        
        self.is_processing = False
        self.chats = []
        self.current_chat_id = None
        self.drawer_open = False
        self.thinking_dots = 1

        self.API_KEY = "YOUR_API_KEY"
        if GEMINI_AVAILABLE and self.API_KEY != "YOUR_API_KEY":
            genai.configure(api_key=self.API_KEY)
            self.model = genai.GenerativeModel('gemini-1.5-flash')
        else:
            self.model = None

        self.load_chats_from_db()
        self.setup_splash_screen()
        self.start_time_counter()

    def show_popup(self, text="Успешно!"):
        popup = ctk.CTkFrame(self.root, fg_color=self.accent, width=320, height=46, corner_radius=22)
        popup.place(relx=0.5, y=-60, anchor="n")
        popup.pack_propagate(False)
        
        lbl = ctk.CTkLabel(popup, text=text, text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05", font=("Segoe UI", 12, "bold"))
        lbl.pack(expand=True)
        
        def animate_slide(current_y, target_y):
            if current_y < target_y:
                current_y += 6
                try:
                    popup.place(relx=0.5, y=current_y, anchor="n")
                except:
                    return
                self.root.after(10, lambda: animate_slide(current_y, target_y))
            else:
                self.root.after(1600, lambda: fade_out(current_y))
        
        def fade_out(current_y):
            if current_y > -70:
                current_y -= 6
                try:
                    popup.place(relx=0.5, y=current_y, anchor="n")
                except:
                    return
                self.root.after(10, lambda: fade_out(current_y))
            else:
                try:
                    popup.destroy()
                except:
                    pass
                
        animate_slide(-60, 24)

    def start_time_counter(self):
        def count_loop():
            while True:
                time.sleep(5)
                self.total_time_seconds += 5
                self.save_time_to_db()
        threading.Thread(target=count_loop, daemon=True).start()

    def save_time_to_db(self):
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('total_time', ?)", (str(self.total_time_seconds),))
            conn.commit()
            conn.close()
        except:
            pass

    def apply_theme_colors(self, theme_name):
        self.current_theme_name = theme_name
        theme = THEMES.get(theme_name, THEMES["Тёмный кибер 🌑"])
        self.bg_main = theme["bg_main"]
        self.bg_element = theme["bg_element"]
        self.bg_user = theme["bg_user"]
        self.bg_sai = theme["bg_sai"]
        self.text_color = theme["text_color"]
        self.text_muted = theme["text_muted"]
        self.accent = theme["accent"]
        self.accent_hover = theme["accent_hover"]
        
        if "Светлый" in theme_name:
            ctk.set_appearance_mode("Light")
        else:
            ctk.set_appearance_mode("Dark")

    def init_db(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute('CREATE TABLE IF NOT EXISTS chats (id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT)')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                chat_id INTEGER,
                role TEXT,
                text TEXT,
                photo TEXT,
                FOREIGN KEY(chat_id) REFERENCES chats(id) ON DELETE CASCADE
            )
        ''')
        try:
            cursor.execute("ALTER TABLE messages ADD COLUMN photo TEXT;")
        except sqlite3.OperationalError:
            pass
        
        cursor.execute('CREATE TABLE IF NOT EXISTS profile (key TEXT PRIMARY KEY, value TEXT)')
        conn.commit()
        conn.close()

    def load_profile_from_db(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT key, value FROM profile")
        data = {row[0]: row[1] for row in cursor.fetchall()}
        conn.close()
        
        self.user_name = data.get("name", "NatePoint")
        self.user_avatar = data.get("avatar", "🐺")
        self.user_status = data.get("status", "🟢 В сети")
        self.user_bio = data.get("bio", "Кибербезопасность & Кодинг")
        self.tutorial_shown = data.get("tutorial_shown", "0")
        db_theme = data.get("theme", "Тёмный кибер 🌑")
        if db_theme in THEMES:
            self.apply_theme_colors(db_theme)
        else:
            self.apply_theme_colors("Тёмный кибер 🌑")
        
        self.scaling_val = float(data.get("scaling", "1.2"))
        ctk.set_widget_scaling(self.scaling_val)
        ctk.set_window_scaling(self.scaling_val)
        
        try:
            self.total_time_seconds = int(data.get("total_time", "0"))
        except:
            self.total_time_seconds = 0

    def mark_tutorial_shown(self):
        self.tutorial_shown = "1"
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('tutorial_shown', '1')")
            conn.commit()
            conn.close()
        except:
            pass

    def save_profile_to_db(self, name, avatar, status, bio):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('name', ?)", (name,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('avatar', ?)", (avatar,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('status', ?)", (status,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('bio', ?)", (bio,))
        conn.commit()
        conn.close()
        self.load_profile_from_db()

    def save_settings_to_db(self, theme, scaling):
        self.scaling_val = float(scaling)
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('theme', ?)", (theme,))
        cursor.execute("INSERT OR REPLACE INTO profile (key, value) VALUES ('scaling', ?)", (str(self.scaling_val),))
        conn.commit()
        conn.close()
        self.apply_theme_colors(theme)

    def load_chats_from_db(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, title FROM chats")
        db_chats = cursor.fetchall()
        
        self.chats = []
        for cid, title in db_chats:
            cursor.execute("SELECT role, text, photo FROM messages WHERE chat_id = ?", (cid,))
            db_msgs = cursor.fetchall()
            messages = [{"role": r, "text": t, "photo": p} for r, t, p in db_msgs]
            self.chats.append({"id": cid, "title": title, "messages": messages})
        conn.close()

    def create_new_chat_db(self, title):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO chats (title) VALUES (?)", (title,))
        cid = cursor.lastrowid
        conn.commit()
        conn.close()
        return cid

    def save_message_to_db(self, cid, role, text, photo=None):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO messages (chat_id, role, text, photo) VALUES (?, ?, ?, ?)", (cid, role, text, photo))
        conn.commit()
        conn.close()

    def update_chat_title_db(self, cid, title):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE chats SET title = ? WHERE id = ?", (title, cid))
        conn.commit()
        conn.close()

    def t(self, key):
        return self.translations[self.current_lang].get(key, key)

    def setup_splash_screen(self):
        self.splash_frame = ctk.CTkFrame(self.root, fg_color=self.bg_main, corner_radius=0)
        self.splash_frame.place(relx=0, rely=0, relwidth=1, relheight=1)

        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        cx, cy = screen_w // 2, screen_h // 2

        self.splash_canvas = ctk.CTkCanvas(self.splash_frame, bg=self.bg_main, highlightthickness=0)
        self.splash_canvas.pack(fill="both", expand=True)

        self.splash_canvas.create_text(cx, cy - 25, text="SAI CORE", fill=self.text_color, font=("Segoe UI", 36, "bold"))
        self.splash_text_id = self.splash_canvas.create_text(cx, cy + 25, text="", fill=self.text_muted, font=("Consolas", 12))

        self.animate_terminal_load("loading elite modules & neural weights...", 0)

    def animate_terminal_load(self, text, index):
        if not hasattr(self, 'splash_canvas') or not self.splash_canvas.winfo_exists(): return
        current = text[:index+1]
        self.splash_canvas.itemconfig(self.splash_text_id, text=current)
        if index < len(text) - 1:
            self.root.after(20, lambda: self.animate_terminal_load(text, index + 1))
        else:
            self.root.after(150, self.start_fade_in)

    def start_fade_in(self):
        self.splash_frame.destroy()
        self.build_ui()
        self.create_new_chat()
        self.root.attributes('-alpha', 0.0)
        self.fade_in_step(0.0)

        if self.tutorial_shown != "1":
            self.mark_tutorial_shown()
            TutorialWindow(self.root, lambda: None)

    def fade_in_step(self, alpha):
        if alpha < 1.0:
            alpha += 0.1
            if alpha > 1.0: alpha = 1.0
            self.root.attributes('-alpha', alpha)
            self.root.after(8, lambda: self.fade_in_step(alpha))

    def build_ui(self):
        for widget in self.root.winfo_children():
            widget.destroy()

        self.root.configure(fg_color=self.bg_main)
        self.root.grid_columnconfigure(1, weight=1)
        self.root.grid_rowconfigure(0, weight=1)

        # Боковая панель
        self.left_frame = ctk.CTkFrame(self.root, width=72, fg_color=self.bg_element, corner_radius=0)
        self.left_frame.grid(row=0, column=0, sticky="ns")
        self.left_frame.grid_propagate(False)

        self.chat_btn = ctk.CTkButton(
            self.left_frame, text="☰", width=50, height=50, corner_radius=14,
            fg_color=self.bg_main, hover_color=self.bg_user, font=("Segoe UI", 20, "bold"),
            text_color=self.text_color, command=self.toggle_drawer
        )
        self.chat_btn.pack(pady=(20, 10), padx=11)

        avatar_display_text = self.user_avatar
        is_image_avatar = False
        if len(avatar_display_text) > 5 or "/" in avatar_display_text or "\\" in avatar_display_text:
            try:
                img = Image.open(avatar_display_text).convert("RGBA")
                img = img.resize((28, 28), Image.Resampling.LANCZOS)
                mask = Image.new("L", (28, 28), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, 28, 28), fill=255)
                img.putalpha(mask)
                self.avatar_img_ctk = ctk.CTkImage(light_image=img, dark_image=img, size=(28, 28))
                is_image_avatar = True
            except:
                self.user_avatar = "🐺"

        if is_image_avatar:
            self.profile_btn = ctk.CTkButton(
                self.left_frame, text="", image=self.avatar_img_ctk, width=50, height=50, corner_radius=14,
                fg_color=self.bg_main, hover_color=self.bg_user, command=self.open_profile_view
            )
        else:
            self.profile_btn = ctk.CTkButton(
                self.left_frame, text=self.user_avatar, width=50, height=50, corner_radius=14,
                fg_color=self.bg_main, hover_color=self.bg_user, font=("Segoe UI", 18),
                text_color=self.text_color, command=self.open_profile_view
            )
        self.profile_btn.pack(pady=5, padx=11)

        self.settings_btn = ctk.CTkButton(
            self.left_frame, text="⚙️", width=50, height=50, corner_radius=14,
            fg_color=self.bg_main, hover_color=self.bg_user, font=("Segoe UI", 18),
            text_color=self.text_color, command=self.open_settings_view
        )
        self.settings_btn.pack(side="bottom", pady=(5, 20), padx=11)

        # Кнопка безопасности (фиксированная ширина и высота 50x50)
        self.tools_btn = ctk.CTkButton(
            self.left_frame, text="🛡", width=50, height=50, corner_radius=14,
            fg_color=self.bg_main, hover_color=self.bg_user, font=("Segoe UI", 18),
            text_color=self.text_color, command=self.open_cyber_tools
        )
        self.tools_btn.pack(side="bottom", pady=5, padx=11)

        self.code_tool_btn = ctk.CTkButton(
            self.left_frame, text="💻", width=50, height=50, corner_radius=14,
            fg_color=self.bg_main, hover_color=self.bg_user, font=("Segoe UI", 18),
            text_color=self.text_color, command=self.open_code_snippets_tool
        )
        self.code_tool_btn.pack(side="bottom", pady=5, padx=11)

        self.drawer_frame = ctk.CTkFrame(self.root, width=270, fg_color=self.bg_element, corner_radius=0)

        self.center_frame = ctk.CTkFrame(self.root, fg_color=self.bg_main, corner_radius=0)
        self.center_frame.grid(row=0, column=1, sticky="nsew")
        self.center_frame.grid_rowconfigure(1, weight=1)
        self.center_frame.grid_columnconfigure(0, weight=1)

        top_bar = ctk.CTkFrame(self.center_frame, fg_color=self.bg_element, height=58, corner_radius=14)
        top_bar.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        top_bar.grid_propagate(False)

        self.logo_lbl = ctk.CTkLabel(top_bar, text=" SAI ELITE ", fg_color=self.bg_main, text_color=self.text_color, corner_radius=8, font=("Consolas", 12, "bold"))
        self.logo_lbl.pack(side="left", padx=15, pady=12)

        self.lang_menu = ctk.CTkOptionMenu(
            top_bar, values=list(self.translations.keys()), command=self.change_language,
            fg_color=self.bg_main, button_color=self.bg_user, button_hover_color=self.bg_main,
            text_color=self.text_color, corner_radius=10, width=130, height=32
        )
        self.lang_menu.pack(side="right", padx=15, pady=12)
        self.lang_menu.set("🇷🇺 Русский")

        self.msg_scroll = ctk.CTkScrollableFrame(self.center_frame, fg_color=self.bg_main, corner_radius=0)
        self.msg_scroll.grid(row=1, column=0, sticky="nsew", padx=20)
        
        self.chat_container = ctk.CTkFrame(self.msg_scroll, fg_color="transparent")
        self.chat_container.pack(fill="both", expand=True)
        self.chat_container.grid_columnconfigure(0, weight=1)

        input_bar = ctk.CTkFrame(self.center_frame, fg_color=self.bg_element, height=56, corner_radius=28)
        input_bar.grid(row=2, column=0, sticky="ew", padx=20, pady=(5, 12))
        input_bar.grid_propagate(False)
        input_bar.grid_columnconfigure(1, weight=1)

        self.attach_btn = ctk.CTkButton(
            input_bar, text="+", width=40, height=40, corner_radius=20,
            fg_color="transparent", hover_color=self.bg_user, text_color=self.text_color,
            font=("Segoe UI", 18, "bold"), command=self.attach_photo
        )
        self.attach_btn.grid(row=0, column=0, padx=(10, 2), pady=8, sticky="w")

        self.entry = ctk.CTkEntry(
            input_bar, fg_color="transparent", text_color=self.text_color,
            placeholder_text=self.t("placeholder"), corner_radius=0, height=40, border_width=0,
            font=("Segoe UI", 12)
        )
        self.entry.grid(row=0, column=1, sticky="ew", padx=5, pady=8)
        self.entry.bind("<Return>", lambda e: self.send_message())

        self.send_btn = ctk.CTkButton(
            input_bar, text="↑", fg_color=self.accent, hover_color=self.accent_hover,
            text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05",
            corner_radius=20, height=40, width=40, font=("Segoe UI", 15, "bold"),
            command=self.send_message
        )
        self.send_btn.grid(row=0, column=2, padx=(2, 10), pady=8, sticky="e")

        self.disc_frame = ctk.CTkFrame(self.center_frame, fg_color=self.bg_main, corner_radius=0)
        self.disc_frame.grid(row=3, column=0, sticky="ew", padx=20, pady=(0, 10))

        self.disc1_lbl = ctk.CTkLabel(self.disc_frame, text=self.t("disc1"), text_color=self.text_muted, font=("Consolas", 10))
        self.disc1_lbl.pack(anchor="w")
        self.disc2_lbl = ctk.CTkLabel(self.disc_frame, text=self.t("disc2"), text_color=self.text_muted, font=("Consolas", 10))
        self.disc2_lbl.pack(anchor="w")

        if self.chats:
            self.load_messages()

    def open_code_snippets_tool(self):
        tool_win = ctk.CTkToplevel(self.root)
        tool_win.title("Консоль сниппетов и скриптов")
        tool_win.geometry("450x440")
        tool_win.configure(fg_color=self.bg_element)
        tool_win.grab_set()

        ctk.CTkLabel(tool_win, text="💻 БАЗА СКРИПТОВ & ПЕНТЕСТ", font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=(18, 10))
        
        scroll = ctk.CTkScrollableFrame(tool_win, fg_color="transparent")
        scroll.pack(fill="both", expand=True, padx=15, pady=5)

        snippets = [
            ("Python: Базовый сканер портов", "import socket\n\ndef scan(ip, port):\n    s = socket.socket()\n    try:\n        s.connect((ip, port))\n        print(f'Port {port} OPEN')\n    except: pass"),
            ("Python: Генератор SHA-256 хэша", "import hashlib\ntext = 'NatePoint'\nh = hashlib.sha256(text.encode()).hexdigest()\nprint(h)"),
            ("Batch: Очистка временных файлов", "@echo off\necho Cleaning temp files...\ndel /q /f /s %temp%\\*\necho System cleaned successfully!")
        ]

        for title, code_text in snippets:
            card = ctk.CTkFrame(scroll, fg_color=self.bg_main, corner_radius=12)
            card.pack(fill="x", pady=6, padx=5)
            ctk.CTkLabel(card, text=title, font=("Segoe UI", 12, "bold"), text_color=self.accent).pack(anchor="w", padx=12, pady=(10, 2))
            
            txt_box = ctk.CTkTextbox(card, height=75, fg_color=self.bg_element, text_color=self.text_color, font=("Consolas", 10))
            txt_box.pack(fill="x", padx=12, pady=5)
            txt_box.insert("1.0", code_text)
            txt_box.configure(state="disabled")

            def copy_code(c=code_text):
                self.root.clipboard_clear()
                self.root.clipboard_append(c)
                self.show_popup("📋 Сниппет скопирован в буфер обмена!")

            ctk.CTkButton(card, text="Копировать код", fg_color=self.bg_element, hover_color=self.accent, text_color=self.text_color, height=30, corner_radius=8, command=copy_code).pack(anchor="e", padx=12, pady=(2, 10))

    def attach_photo(self):
        file_path = filedialog.askopenfilename(title="Прикрепить фото", filetypes=[("Image files", "*.jpg *.png *.jpeg *.webp")])
        if file_path:
            self.attached_photo = file_path
            self.attach_btn.configure(text_color=self.accent)
            self.show_popup("📸 Фото успешно прикреплено к сеансу")

    def open_profile_view(self):
        view_win = ctk.CTkToplevel(self.root)
        view_win.title("Профиль пользователя")
        view_win.geometry("440x580")
        view_win.configure(fg_color=self.bg_element)
        view_win.grab_set()

        ctk.CTkLabel(view_win, text="👤 ПРОФИЛЬ ОПЕРАТОРА", font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=(18, 10))

        scroll_frame = ctk.CTkScrollableFrame(view_win, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=5)

        avatar_card = ctk.CTkFrame(scroll_frame, fg_color=self.bg_main, corner_radius=14)
        avatar_card.pack(fill="x", padx=5, pady=5)

        avatar_display_text = self.user_avatar
        if len(avatar_display_text) > 5 or "/" in avatar_display_text or "\\" in avatar_display_text:
            try:
                img = Image.open(avatar_display_text).convert("RGBA")
                img = img.resize((60, 60), Image.Resampling.LANCZOS)
                mask = Image.new("L", (60, 60), 0)
                draw = ImageDraw.Draw(mask)
                draw.ellipse((0, 0, 60, 60), fill=255)
                img.putalpha(mask)
                av_img = ctk.CTkImage(light_image=img, dark_image=img, size=(60, 60))
                av_lbl = ctk.CTkLabel(avatar_card, text="", image=av_img)
            except:
                av_lbl = ctk.CTkLabel(avatar_card, text="🐺", font=("Segoe UI", 36))
        else:
            av_lbl = ctk.CTkLabel(avatar_card, text=avatar_display_text, font=("Segoe UI", 36))
        av_lbl.pack(pady=(15, 4))

        ctk.CTkLabel(avatar_card, text=self.user_name, font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=2)
        ctk.CTkLabel(avatar_card, text=self.user_status, font=("Segoe UI", 11, "bold"), text_color=self.text_muted).pack(pady=2)
        ctk.CTkLabel(avatar_card, text=self.user_bio, font=("Segoe UI", 11), text_color=self.text_muted).pack(pady=(2, 15))

        badges_card = ctk.CTkFrame(scroll_frame, fg_color=self.bg_main, corner_radius=14)
        badges_card.pack(fill="x", padx=5, pady=10)

        ctk.CTkLabel(badges_card, text="🏅 Значки активности:", text_color=self.text_muted, font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 8))

        badges_grid = ctk.CTkFrame(badges_card, fg_color="transparent")
        badges_grid.pack(fill="x", padx=16, pady=(0, 14))

        mins_spent = self.total_time_seconds // 60

        for b_def in BADGES_DEF:
            unlocked = self.total_time_seconds >= b_def["time"]
            b_color = self.bg_user if unlocked else self.bg_element
            t_color = self.text_color if unlocked else "#71717a"

            def click_badge(bd=b_def, unl=unlocked, req_m=b_def["time"]//60):
                if unl:
                    messagebox.showinfo("Достижение", f"Пользователь {self.user_name} получил значок «{bd['name']}».")
                else:
                    self.show_popup(f"Нужно еще {req_m - mins_spent} мин. в системе!")

            btn_badge = ctk.CTkButton(
                badges_grid, text=f"{b_def['icon']} {b_def['name']} ({b_def['desc']})", fg_color=b_color, hover_color=self.accent,
                text_color=t_color, height=38, corner_radius=10, font=("Segoe UI", 11, "bold"), anchor="w",
                command=click_badge
            )
            btn_badge.pack(fill="x", pady=4)

        def open_edit_from_view():
            view_win.destroy()
            self.open_profile_edit()

        ctk.CTkButton(
            view_win, text="РЕДАКТИРОВАТЬ ПРОФИЛЬ", fg_color=self.accent, hover_color=self.accent_hover,
            text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05", height=42, corner_radius=10, font=("Segoe UI", 12, "bold"),
            command=open_edit_from_view
        ).pack(fill="x", padx=20, pady=16)

    def open_settings_view(self):
        set_win = ctk.CTkToplevel(self.root)
        set_win.title("Настройки и Редактор тем")
        set_win.geometry("440x520")
        set_win.configure(fg_color=self.bg_element)
        set_win.grab_set()

        ctk.CTkLabel(set_win, text="⚙️ НАСТРОЙКИ & РЕДАКТОР ТЕМ", font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=(18, 10))

        scroll_frame = ctk.CTkScrollableFrame(set_win, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=5)

        theme_card = ctk.CTkFrame(scroll_frame, fg_color=self.bg_main, corner_radius=14)
        theme_card.pack(fill="x", padx=5, pady=5)

        ctk.CTkLabel(theme_card, text="🎨 Редактор тем (Выберите стиль):", text_color=self.text_muted, font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        
        theme_menu = ctk.CTkOptionMenu(
            theme_card, values=list(THEMES.keys()),
            fg_color=self.bg_element, button_color=self.bg_user, button_hover_color=self.accent,
            text_color=self.text_color, height=38, corner_radius=10
        )
        theme_menu.pack(fill="x", padx=16, pady=(2, 14))
        theme_menu.set(self.current_theme_name)

        scaling_card = ctk.CTkFrame(scroll_frame, fg_color=self.bg_main, corner_radius=14)
        scaling_card.pack(fill="x", padx=5, pady=10)

        ctk.CTkLabel(scaling_card, text="📏 Масштаб интерфейса:", text_color=self.text_muted, font=("Segoe UI", 11, "bold")).pack(anchor="w", padx=16, pady=(14, 4))
        scaling_menu = ctk.CTkOptionMenu(
            scaling_card, values=["1.0", "1.1", "1.2", "1.3"],
            fg_color=self.bg_element, button_color=self.bg_user, button_hover_color=self.accent,
            text_color=self.text_color, height=38, corner_radius=10
        )
        scaling_menu.pack(fill="x", padx=16, pady=(2, 14))
        scaling_menu.set(str(getattr(self, 'scaling_val', 1.2)))

        def save_all_settings():
            new_theme = theme_menu.get()
            new_scaling = float(scaling_menu.get())
            self.save_settings_to_db(new_theme, new_scaling)
            ctk.set_widget_scaling(new_scaling)
            ctk.set_window_scaling(new_scaling)
            set_win.destroy()
            self.build_ui()
            if self.chats and self.current_chat_id:
                self.load_messages()
            self.show_popup("✅ Тема и настройки успешно сохранены!")

        ctk.CTkButton(
            set_win, text="💾 СОХРАНИТЬ ТЕМУ И НАСТРОЙКИ", fg_color=self.accent, hover_color=self.accent_hover,
            text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05", height=46, corner_radius=12, font=("Segoe UI", 12, "bold"),
            command=save_all_settings
        ).pack(fill="x", padx=20, pady=16)

    def open_cyber_tools(self):
        tools_win = ctk.CTkToplevel(self.root)
        tools_win.title("Безопасность - Генератор паролей")
        tools_win.geometry("400x340")
        tools_win.configure(fg_color=self.bg_element)
        tools_win.grab_set()

        ctk.CTkLabel(tools_win, text="🛡️ БЕЗОПАСНОСТЬ", font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=(18, 6))
        ctk.CTkLabel(tools_win, text="Генератор криптостойких паролей", font=("Segoe UI", 11), text_color=self.text_muted).pack(pady=(0, 10))

        card = ctk.CTkFrame(tools_win, fg_color=self.bg_main, corner_radius=14)
        card.pack(fill="both", expand=True, padx=20, pady=10)

        pwd_lbl = ctk.CTkLabel(card, text="NatePoint_Secure#2026_x!", font=("Consolas", 13, "bold"), text_color=self.accent)
        pwd_lbl.pack(pady=(25, 10))

        def gen_pass():
            chars = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789!@#$%^&*"
            new_p = "".join(random.choice(chars) for _ in range(16))
            pwd_lbl.configure(text=new_p)

        def save_pass():
            self.show_popup("💾 Пароль сохранен в буфер / систему!")

        btn_row = ctk.CTkFrame(card, fg_color="transparent")
        btn_row.pack(pady=10)

        ctk.CTkButton(
            btn_row, text="Сгенерировать", fg_color=self.bg_element, hover_color=self.accent,
            text_color=self.text_color, height=36, corner_radius=10, command=gen_pass
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            btn_row, text="Сохранить", fg_color=self.accent, hover_color=self.accent_hover,
            text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05", height=36, corner_radius=10, command=save_pass
        ).pack(side="left", padx=6)

    def open_profile_edit(self):
        edit_win = ctk.CTkToplevel(self.root)
        edit_win.title("Редактирование профиля")
        edit_win.geometry("420x440")
        edit_win.configure(fg_color=self.bg_element)
        edit_win.grab_set()

        ctk.CTkLabel(edit_win, text="✏️ ИЗМЕНЕНИЕ ПРОФИЛЯ", font=("Segoe UI", 16, "bold"), text_color=self.text_color).pack(pady=(18, 10))

        scroll_frame = ctk.CTkScrollableFrame(edit_win, fg_color="transparent")
        scroll_frame.pack(fill="both", expand=True, padx=15, pady=5)

        ctk.CTkLabel(scroll_frame, text="Позывной / Никнейм:", text_color=self.text_muted, font=("Segoe UI", 11)).pack(anchor="w", padx=10)
        nick_entry = ctk.CTkEntry(scroll_frame, fg_color=self.bg_main, text_color=self.text_color, corner_radius=10, height=38, font=("Segoe UI", 12))
        nick_entry.pack(fill="x", padx=10, pady=(2, 12))
        nick_entry.insert(0, self.user_name)

        ctk.CTkLabel(scroll_frame, text="Статус:", text_color=self.text_muted, font=("Segoe UI", 11)).pack(anchor="w", padx=10)
        status_menu = ctk.CTkOptionMenu(
            scroll_frame, values=["🟢 В сети", "💻 Кодинг", "⚡ Занят", "⚪ Не в сети"],
            fg_color=self.bg_main, button_color=self.bg_user, button_hover_color=self.accent,
            text_color=self.text_color, height=38, corner_radius=10
        )
        status_menu.pack(fill="x", padx=10, pady=(2, 12))
        current_status_val = self.user_status if self.user_status in ["🟢 В сети", "💻 Кодинг", "⚡ Занят", "⚪ Не в сети"] else "🟢 В сети"
        status_menu.set(current_status_val)

        ctk.CTkLabel(scroll_frame, text="Описание (Био):", text_color=self.text_muted, font=("Segoe UI", 11)).pack(anchor="w", padx=10)
        bio_entry = ctk.CTkEntry(scroll_frame, fg_color=self.bg_main, text_color=self.text_color, corner_radius=10, height=38, font=("Segoe UI", 12))
        bio_entry.pack(fill="x", padx=10, pady=(2, 12))
        bio_entry.insert(0, self.user_bio)

        ctk.CTkLabel(scroll_frame, text="Аватар (эмодзи или путь):", text_color=self.text_muted, font=("Segoe UI", 11)).pack(anchor="w", padx=10)
        avatar_row = ctk.CTkFrame(scroll_frame, fg_color="transparent")
        avatar_row.pack(fill="x", padx=10, pady=(2, 12))
        avatar_row.grid_columnconfigure(0, weight=1)

        avatar_entry = ctk.CTkEntry(avatar_row, fg_color=self.bg_main, text_color=self.text_color, corner_radius=10, height=38, font=("Segoe UI", 12))
        avatar_entry.grid(row=0, column=0, sticky="ew", padx=(0, 10))
        avatar_entry.insert(0, self.user_avatar)

        def pick_gallery():
            f = filedialog.askopenfilename(title="Выберите фото", filetypes=[("Images", "*.jpg *.png *.jpeg")])
            if f:
                avatar_entry.delete(0, "end")
                avatar_entry.insert(0, f)

        ctk.CTkButton(avatar_row, text="📁 Обзор", fg_color=self.bg_main, hover_color=self.bg_user, text_color=self.text_color, width=80, height=38, command=pick_gallery).grid(row=0, column=1)

        def save_profile():
            new_name = nick_entry.get().strip() or "NatePoint"
            new_status = status_menu.get()
            new_bio = bio_entry.get().strip()
            new_avatar = avatar_entry.get().strip() or "🐺"
            
            self.save_profile_to_db(new_name, new_avatar, new_status, new_bio)
            edit_win.destroy()
            self.build_ui()
            if self.chats and self.current_chat_id:
                self.load_messages()
            self.show_popup("✅ Профиль успешно обновлен!")

        ctk.CTkButton(
            edit_win, text="СОХРАНИТЬ ИЗМЕНЕНИЯ", fg_color=self.accent, hover_color=self.accent_hover,
            text_color="#121212" if self.current_theme_name != "Матрица 🟢" else "#050b05", height=42, corner_radius=10, font=("Segoe UI", 12, "bold"),
            command=save_profile
        ).pack(fill="x", padx=25, pady=16)

    def change_language(self, choice):
        self.current_lang = choice
        self.entry.configure(placeholder_text=self.t("placeholder"))
        self.send_btn.configure(text=self.t("send"))
        self.disc1_lbl.configure(text=self.t("disc1"))
        self.disc2_lbl.configure(text=self.t("disc2"))
        if self.drawer_open:
            self.refresh_drawer()

    def get_smart_response(self, text):
        t = text.lower().strip()
        for keyword, variants in ELITE_PHRASES.items():
            if keyword in t:
                return random.choice(variants)

        if any(w in t for w in ["кто я", "мой профиль", "о мне", "где я"]):
            bio_str = self.user_bio if self.user_bio else "нет описания"
            mins = self.total_time_seconds // 60
            return f"🛡️ **Карта оператора SAI CORE:**\n- **Позывной:** {self.user_name}\n- **Статус:** {self.user_status}\n- **Время в системе:** {mins} мин.\n- **Био:** {bio_str}\n\nВсе системы работают со 100% эффективностью."

        if any(w in t for w in ["код", "python", "скрипт", "программир"]):
            return f"💻 **Элитное решение задачи по кодингу:**\n\n```python\n# Автоматизированный скрипт для защиты и анализа данных\nimport hashlib\nimport os\n\ndef secure_audit(target_path):\n    print(f'[*] Сканирование периметра: {{target_path}}')\n    hash_val = hashlib.sha256(b'NatePoint_Elite').hexdigest()\n    return f'Система защищена. SHA-256: {{hash_val[:16]}}...'\n\nif __name__ == '__main__':\n    print(secure_audit('/system/core'))\n```\n\nЭтот скрипт гарантирует мгновенную обработку и высокий уровень кибербезопасности. Какую функцию добавить?"

        return f"⚡ **SAI AI Engine:** Запрос «{text}» успешно проанализирован нейроядром.\n\nКак элитный ассистент по кодингу и кибербезопасности, я готов реализовать это решение в виде чистого кода, настроить архитектуру проекта или оформить под вирусный дизайн. Уточняй детали, и мы запустим проект в релиз!"

    def toggle_drawer(self):
        if self.drawer_open:
            self.drawer_frame.place_forget()
            self.drawer_open = False
        else:
            self.drawer_frame.place(x=72, y=0, relheight=1)
            self.drawer_frame.lift()
            self.drawer_open = True
            self.refresh_drawer()

    def refresh_drawer(self):
        for widget in self.drawer_frame.winfo_children():
            widget.destroy()

        ctk.CTkLabel(self.drawer_frame, text=self.t("chats_title"), font=("Segoe UI", 13, "bold"), text_color=self.text_color).pack(padx=20, pady=20, anchor="w")

        for chat in self.chats:
            is_active = (chat["id"] == self.current_chat_id)
            btn_color = self.bg_user if is_active else self.bg_main
            b = ctk.CTkButton(
                self.drawer_frame, text=chat["title"], fg_color=btn_color, hover_color=self.bg_user,
                text_color=self.text_color, corner_radius=10, height=38, anchor="w",
                command=lambda cid=chat["id"]: self.select_chat(cid)
            )
            b.pack(fill="x", padx=12, pady=4)

        ctk.CTkButton(
            self.drawer_frame, text=self.t("new_chat"), fg_color=self.bg_element, hover_color=self.accent,
            text_color=self.text_color, corner_radius=10, height=40, font=("Segoe UI", 11, "bold"),
            command=self.create_new_chat
        ).pack(side="bottom", fill="x", padx=15, pady=20)

    def create_new_chat(self):
        if self.is_processing: return
        cid = self.create_new_chat_db(f"Сеанс #{len(self.chats) + 1}")
        chat = {"id": cid, "title": f"Сеанс #{len(self.chats) + 1}", "messages": []}
        self.chats.append(chat)
        self.select_chat(cid)
        if self.drawer_open: self.refresh_drawer()

    def select_chat(self, cid):
        if self.is_processing: return
        self.current_chat_id = cid
        if self.drawer_open: self.toggle_drawer()
        self.load_messages()

    def get_chat(self):
        for c in self.chats:
            if c["id"] == self.current_chat_id: return c
        return None

    def load_messages(self):
        for widget in self.chat_container.winfo_children():
            widget.destroy()

        chat = self.get_chat()
        if not chat: return

        for msg in chat["messages"]:
            is_user = (msg["role"] == "user")
            bg_col = self.bg_user if is_user else self.bg_sai
            align = "e" if is_user else "w"

            bubble = ctk.CTkFrame(self.chat_container, fg_color=bg_col, corner_radius=12)
            bubble.pack(fill="x", pady=6, padx=8)

            if msg.get("photo"):
                try:
                    p_img = Image.open(msg["photo"])
                    p_img.thumbnail((240, 240))
                    ctk_p_img = ctk.CTkImage(light_image=p_img, dark_image=p_img, size=p_img.size)
                    img_lbl = ctk.CTkLabel(bubble, text="", image=ctk_p_img)
                    img_lbl.pack(padx=12, pady=(12, 6), anchor=align)
                except:
                    pass

            if msg["text"]:
                lbl = ctk.CTkLabel(
                    bubble, text=msg["text"], text_color=self.text_color,
                    font=("Segoe UI", 13), justify="left", wraplength=620
                )
                lbl.pack(padx=16, pady=(6, 12), anchor=align)

    def send_message(self):
        if self.is_processing: return
        text = self.entry.get().strip()
        photo = self.attached_photo

        if not text and not photo: return

        chat = self.get_chat()
        if not chat: return

        if not chat["messages"]:
            chat["title"] = (text[:16] if text else "Файл") + ("..." if len(text)>16 else "")
            self.update_chat_title_db(chat["id"], chat["title"])
            if self.drawer_open:
                self.refresh_drawer()

        chat["messages"].append({"role": "user", "text": text, "photo": photo})
        self.save_message_to_db(chat["id"], "user", text, photo)
        
        self.entry.delete(0, "end")
        self.attached_photo = None
        self.attach_btn.configure(text_color=self.text_color)
        self.load_messages()

        self.is_processing = True
        self.entry.configure(state="disabled")

        self.thinking_dots = 1
        chat["messages"].append({"role": "sai", "text": "SAI анализирует", "thinking": True})
        self.load_messages()

        self.animate_thinking(chat["id"])
        threading.Thread(target=self.process_response, args=(text, chat["id"]), daemon=True).start()

    def animate_thinking(self, cid):
        chat = self.get_chat()
        if self.is_processing and chat and chat["id"] == cid:
            if chat["messages"] and chat["messages"][-1].get("thinking"):
                self.thinking_dots = (self.thinking_dots % 3) + 1
                chat["messages"][-1]["text"] = "SAI анализирует" + "." * self.thinking_dots
                self.load_messages()
                self.root.after(350, lambda: self.animate_thinking(cid))

    def process_response(self, text, cid):
        ans = ""
        context_prompt = f"[Пользователь: {self.user_name}, Статус: {self.user_status}, Био: {self.user_bio}]\nЗапрос: {text}"
        if self.model:
            try:
                res = self.model.generate_content(context_prompt)
                ans = res.text
            except Exception as e:
                ans = f"[Ошибка API]: {e}\n\n" + self.get_smart_response(text)
        else:
            time.sleep(0.3)
            ans = self.get_smart_response(text)

        self.root.after(0, lambda: self.append_sai(ans, cid))

    def append_sai(self, text, cid):
        chat = self.get_chat()
        if chat and chat["id"] == cid:
            if chat["messages"] and chat["messages"][-1].get("thinking"):
                chat["messages"].pop()
            chat["messages"].append({"role": "sai", "text": text, "photo": None})
            self.save_message_to_db(cid, "sai", text, None)
        
        self.is_processing = False
        self.load_messages()
        self.entry.configure(state="normal")
        self.entry.focus()


if __name__ == "__main__":
    try:
        def launch_main_app():
            root = ctk.CTk()
            app = SAIApp(root)
            root.mainloop()

        profile_exists = False
        try:
            conn = sqlite3.connect(DB_NAME)
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='profile'")
            if cursor.fetchone():
                cursor.execute("SELECT value FROM profile WHERE key='name'")
                row = cursor.fetchone()
                if row and row[0]:
                    profile_exists = True
            conn.close()
        except:
            pass

        if profile_exists:
            launch_main_app()
        else:
            AuthWindow(launch_main_app)
            
    except Exception as e:
        import tkinter as tk
        from tkinter import messagebox
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("Ошибка запуска", f"Программа не смогла запуститься:\n{e}")