import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import base64
import os
import sys
import json
from cryptography.hazmat.primitives.asymmetric import rsa, padding
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

def resource_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', APP_DIR)
    return os.path.join(base_path, relative_path)

def get_config_path():
    appdata = os.getenv("APPDATA") or os.path.expanduser("~")
    cfg_dir = os.path.join(appdata, "ShifratioLite")
    os.makedirs(cfg_dir, exist_ok=True)
    return os.path.join(cfg_dir, "lite_config.json")

LANG_DATA = {
    "en": {
        "title": "Shifratio Lite 1.2",
        "menu_lang": "Language",
        "menu_about": "About",
        "grp_mode": "Cipher Mode",
        "mode_rsa": "RSA-2048 (Public / Private)",
        "mode_aes": "AES-256-GCM (Symmetric Key)",
        "mode_rsa_aes": "RSA + AES (RSA first, then AES)",
        "mode_aes_rsa": "AES + RSA (AES first, then RSA)",
        "grp_keys": "Active Keys",
        "key_missing": "Missing",
        "btn_gen_rsa": "Create RSA Keys...",
        "btn_gen_aes": "Create AES Key...",
        "btn_sel_pub": "public.key...",
        "btn_sel_priv": "private.key...",
        "btn_sel_aes": "aes.key...",
        "lbl_input": "Source Text / Ciphertext:",
        "btn_paste": "Paste",
        "btn_clear": "Clear",
        "btn_encrypt": "Encrypt",
        "btn_decrypt": "Decrypt",
        "lbl_output": "Result:",
        "btn_copy": "Copy",
        "status_ready": "Ready • Shifratio Lite 1.2",
        "msg_warn": "Warning",
        "msg_err": "Error",
        "msg_info": "Information",
        "err_empty": "Input field is empty.",
        "err_no_key": "Key file is missing: ",
        "err_dec": "Decryption failed. Wrong key, mode, or corrupted text.",
        "ok_rsa_gen": "RSA keys created and linked:\n• Public: {0}\n• Private: {1}",
        "ok_aes_gen": "AES key created and linked:\n• {0}",
        "ok_key_sel": "Key linked:\n{0}",
        "ok_copy": "Copied to clipboard.",
        "about_title": "About Shifratio Lite 1.2",
        "about_ver": "Version 1.2 (Lightweight Edition)",
        "about_desc": "Minimalist RSA-2048 & AES-256-GCM text encryption utility with single and dual-layer modes.",
        "btn_close": "Close"
    },
    "ru": {
        "title": "Shifratio Lite 1.2",
        "menu_lang": "Язык / Language",
        "menu_about": "О программе",
        "grp_mode": "Алгоритм шифрования",
        "mode_rsa": "RSA-2048 (Public / Private)",
        "mode_aes": "AES-256-GCM (Симметричный ключ)",
        "mode_rsa_aes": "RSA + AES (Сначала RSA, сверху AES)",
        "mode_aes_rsa": "AES + RSA (Сначала AES, сверху RSA)",
        "grp_keys": "Активные ключи",
        "key_missing": "Не задан",
        "btn_gen_rsa": "Создать ключи RSA...",
        "btn_gen_aes": "Создать ключ AES...",
        "btn_sel_pub": "public.key...",
        "btn_sel_priv": "private.key...",
        "btn_sel_aes": "aes.key...",
        "lbl_input": "Исходный текст или шифр:",
        "btn_paste": "Вставить",
        "btn_clear": "Очистить",
        "btn_encrypt": "Зашифровать",
        "btn_decrypt": "Расшифровать",
        "lbl_output": "Результат:",
        "btn_copy": "Скопировать",
        "status_ready": "Готов к работе • Shifratio Lite 1.2",
        "msg_warn": "Внимание",
        "msg_err": "Ошибка",
        "msg_info": "Информация",
        "err_empty": "Поле ввода пустое.",
        "err_no_key": "Ключ не найден: ",
        "err_dec": "Ошибка расшифровки. Неверный ключ, режим или повреждённый текст.",
        "ok_rsa_gen": "Ключи RSA созданы и подключены:\n• Public: {0}\n• Private: {1}",
        "ok_aes_gen": "Ключ AES создан и подключён:\n• {0}",
        "ok_key_sel": "Ключ подключён:\n{0}",
        "ok_copy": "Скопировано в буфер обмена.",
        "about_title": "О программе Shifratio Lite 1.2",
        "about_ver": "Версия 1.2 (Облегчённая редакция)",
        "about_desc": "Минималистичная утилита шифрования текста на базе RSA-2048 и AES-256-GCM с одиночными и двойными режимами.",
        "btn_close": "Закрыть"
    }
}
class ShifratioLiteApp:
    def __init__(self, root):
        self.root = root
        self.config_file = get_config_path()
        self.config = self._load_config()
        self.lang = self.config.get("lang", "en")

        self.style = ttk.Style()
        if "vista" in self.style.theme_names():
            self.style.theme_use("vista")
        elif "clam" in self.style.theme_names():
            self.style.theme_use("clam")

        self.style.configure("TFrame", background="#F3F4F6")
        self.style.configure("TLabelframe", background="#F3F4F6")
        self.style.configure("TLabelframe.Label", background="#F3F4F6", font=("Segoe UI", 9, "bold"), foreground="#111827")
        self.style.configure("TLabel", background="#F3F4F6", font=("Segoe UI", 9), foreground="#111827")
        self.style.configure("TRadiobutton", background="#F3F4F6", font=("Segoe UI", 9))
        self.style.configure("TButton", font=("Segoe UI", 9), padding=4)
        self.style.configure("Accent.TButton", font=("Segoe UI", 9, "bold"), padding=6)

        self.root.configure(bg="#F3F4F6")
        self.root.geometry("660x585")
        self.root.minsize(610, 540)
        self._apply_window_icon(self.root)

        self.algo_var = tk.StringVar(value="RSA")
        self._build_ui()
        self.update_texts()

    def _load_config(self):
        default_cfg = {
            "lang": "en",
            "public_key": os.path.join(APP_DIR, "public.key"),
            "private_key": os.path.join(APP_DIR, "private.key"),
            "aes_key": os.path.join(APP_DIR, "aes.key")
        }
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    default_cfg.update(json.load(f))
            except Exception:
                pass
        return default_cfg

    def _save_config(self):
        try:
            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(self.config, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _apply_window_icon(self, win):
        icon_file = resource_path("icon.ico")
        if os.path.exists(icon_file):
            try:
                win.iconbitmap(icon_file)
            except Exception:
                pass

    def t(self, key):
        return LANG_DATA[self.lang].get(key, key)

    def _build_ui(self):
        self.menubar = tk.Menu(self.root)
        self.root.config(menu=self.menubar)

        self.lang_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="", menu=self.lang_menu)
        self.menubar.add_command(label="", command=self.show_about)

        self.lang_menu.add_command(label="English", command=lambda: self.set_language("en"))
        self.lang_menu.add_command(label="Русский", command=lambda: self.set_language("ru"))

        main_box = ttk.Frame(self.root, padding=12)
        main_box.pack(fill="both", expand=True)

        top_grid = ttk.Frame(main_box)
        top_grid.pack(fill="x", pady=(0, 8))
        top_grid.columnconfigure(0, weight=1)
        top_grid.columnconfigure(1, weight=1)

        self.grp_mode = ttk.LabelFrame(top_grid, text="", padding=8)
        self.grp_mode.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.rb_rsa = ttk.Radiobutton(self.grp_mode, text="", variable=self.algo_var, value="RSA")
        self.rb_aes = ttk.Radiobutton(self.grp_mode, text="", variable=self.algo_var, value="AES")
        self.rb_rsa_aes = ttk.Radiobutton(self.grp_mode, text="", variable=self.algo_var, value="RSA_AES")
        self.rb_aes_rsa = ttk.Radiobutton(self.grp_mode, text="", variable=self.algo_var, value="AES_RSA")
        self.rb_rsa.pack(anchor="w", pady=1)
        self.rb_aes.pack(anchor="w", pady=1)
        self.rb_rsa_aes.pack(anchor="w", pady=1)
        self.rb_aes_rsa.pack(anchor="w", pady=1)

        self.grp_keys = ttk.LabelFrame(top_grid, text="", padding=8)
        self.grp_keys.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        self.lbl_pub_stat = ttk.Label(self.grp_keys, text="", font=("Consolas", 8))
        self.lbl_priv_stat = ttk.Label(self.grp_keys, text="", font=("Consolas", 8))
        self.lbl_aes_stat = ttk.Label(self.grp_keys, text="", font=("Consolas", 8))
        self.lbl_pub_stat.pack(anchor="w", pady=2)
        self.lbl_priv_stat.pack(anchor="w", pady=2)
        self.lbl_aes_stat.pack(anchor="w", pady=2)

        key_btns = ttk.Frame(main_box)
        key_btns.pack(fill="x", pady=(0, 8))
        self.btn_gen_rsa = ttk.Button(key_btns, text="", command=self.generate_rsa_action)
        self.btn_gen_aes = ttk.Button(key_btns, text="", command=self.generate_aes_action)
        self.btn_sel_pub = ttk.Button(key_btns, text="", command=lambda: self.select_key_action("public_key"))
        self.btn_sel_priv = ttk.Button(key_btns, text="", command=lambda: self.select_key_action("private_key"))
        self.btn_sel_aes = ttk.Button(key_btns, text="", command=lambda: self.select_key_action("aes_key"))

        self.btn_gen_rsa.pack(side="left", padx=(0, 4))
        self.btn_gen_aes.pack(side="left", padx=(0, 8))
        self.btn_sel_pub.pack(side="left", padx=(0, 3))
        self.btn_sel_priv.pack(side="left", padx=(0, 3))
        self.btn_sel_aes.pack(side="left")

        in_bar = ttk.Frame(main_box)
        in_bar.pack(fill="x", pady=(0, 4))
        self.lbl_input = ttk.Label(in_bar, text="", font=("Segoe UI", 9, "bold"))
        self.lbl_input.pack(side="left")

        self.btn_clear = ttk.Button(in_bar, text="", width=10, command=lambda: self.input_text.delete("1.0", tk.END))
        self.btn_clear.pack(side="right", padx=(4, 0))
        self.btn_paste = ttk.Button(in_bar, text="", width=10, command=self.paste_text)
        self.btn_paste.pack(side="right")

        self.input_text = tk.Text(main_box, height=5, font=("Consolas", 10), relief="solid", borderwidth=1, padx=6, pady=6)
        self.input_text.pack(fill="x", pady=(0, 8))

        btn_bar = ttk.Frame(main_box)
        btn_bar.pack(fill="x", pady=(0, 8))
        self.btn_encrypt = ttk.Button(btn_bar, text="", style="Accent.TButton", command=self.encrypt_text_action)
        self.btn_encrypt.pack(side="left", expand=True, fill="x", padx=(0, 5))
        self.btn_decrypt = ttk.Button(btn_bar, text="", style="Accent.TButton", command=self.decrypt_text_action)
        self.btn_decrypt.pack(side="right", expand=True, fill="x", padx=(5, 0))

        out_bar = ttk.Frame(main_box)
        out_bar.pack(fill="x", pady=(0, 4))
        self.lbl_output = ttk.Label(out_bar, text="", font=("Segoe UI", 9, "bold"))
        self.lbl_output.pack(side="left")
        self.btn_copy = ttk.Button(out_bar, text="", command=self.copy_result)
        self.btn_copy.pack(side="right")

        self.output_text = tk.Text(main_box, height=6, font=("Consolas", 10), bg="#FFFFFF", relief="solid", borderwidth=1, padx=6, pady=6)
        self.output_text.pack(fill="both", expand=True)

        def _universal_hotkeys(event):
            if event.keycode == 86:
                event.widget.event_generate("<<Paste>>")
            elif event.keycode == 67:
                event.widget.event_generate("<<Copy>>")
            elif event.keycode == 65:
                event.widget.event_generate("<<SelectAll>>")

        self.input_text.bind("<Control-KeyPress>", _universal_hotkeys)
        self.output_text.bind("<Control-KeyPress>", _universal_hotkeys)

        self.status_var = tk.StringVar(value="")
        ttk.Label(self.root, textvariable=self.status_var, relief="sunken", anchor="w", padding=(10, 3), font=("Segoe UI", 8)).pack(side="bottom", fill="x")
    def set_language(self, lang_code):
        self.lang = lang_code
        self.config["lang"] = lang_code
        self._save_config()
        self.update_texts()

    def update_texts(self):
        self.root.title(self.t("title"))
        self.menubar.entryconfig(1, label=self.t("menu_lang"))
        self.menubar.entryconfig(2, label=self.t("menu_about"))

        self.grp_mode.config(text=self.t("grp_mode"))
        self.rb_rsa.config(text=self.t("mode_rsa"))
        self.rb_aes.config(text=self.t("mode_aes"))
        self.rb_rsa_aes.config(text=self.t("mode_rsa_aes"))
        self.rb_aes_rsa.config(text=self.t("mode_aes_rsa"))

        self.grp_keys.config(text=self.t("grp_keys"))
        self.refresh_key_status()

        self.btn_gen_rsa.config(text=self.t("btn_gen_rsa"))
        self.btn_gen_aes.config(text=self.t("btn_gen_aes"))
        self.btn_sel_pub.config(text=self.t("btn_sel_pub"))
        self.btn_sel_priv.config(text=self.t("btn_sel_priv"))
        self.btn_sel_aes.config(text=self.t("btn_sel_aes"))

        self.lbl_input.config(text=self.t("lbl_input"))
        self.btn_paste.config(text=self.t("btn_paste"))
        self.btn_clear.config(text=self.t("btn_clear"))
        self.btn_encrypt.config(text=self.t("btn_encrypt"))
        self.btn_decrypt.config(text=self.t("btn_decrypt"))
        self.lbl_output.config(text=self.t("lbl_output"))
        self.btn_copy.config(text=self.t("btn_copy"))

        self.status_var.set(self.t("status_ready"))

    def _short_path(self, p):
        if len(p) <= 24:
            return p
        return f"{p[:8]}...{p[-13:]}"

    def refresh_key_status(self):
        items = [
            ("public.key ", "public_key", self.lbl_pub_stat),
            ("private.key", "private_key", self.lbl_priv_stat),
            ("aes.key    ", "aes_key", self.lbl_aes_stat)
        ]
        for label_name, cfg_key, widget in items:
            kp = self.config.get(cfg_key, "")
            if kp and os.path.exists(kp):
                widget.config(text=f"{label_name}: {self._short_path(kp)}", foreground="#059669")
            else:
                widget.config(text=f"{label_name}: {self.t('key_missing')}", foreground="#DC2626")

    def _get_key_b64(self, cfg_key, display_name) -> bytes:
        kp = self.config.get(cfg_key, "")
        if not kp or not os.path.exists(kp):
            raise FileNotFoundError(self.t("err_no_key") + display_name)
        with open(kp, "r", encoding="utf-8") as f:
            return base64.b64decode(f.read().strip())

    def generate_rsa_action(self):
        pub_p = filedialog.asksaveasfilename(initialdir=APP_DIR, initialfile="public.key", defaultextension=".key")
        if not pub_p:
            return
        priv_p = filedialog.asksaveasfilename(initialdir=os.path.dirname(pub_p), initialfile="private.key", defaultextension=".key")
        if not priv_p:
            return
        priv = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        with open(pub_p, "w", encoding="utf-8") as f:
            f.write(base64.b64encode(priv.public_key().public_bytes(serialization.Encoding.DER, serialization.PublicFormat.SubjectPublicKeyInfo)).decode("utf-8"))
        with open(priv_p, "w", encoding="utf-8") as f:
            f.write(base64.b64encode(priv.private_bytes(serialization.Encoding.DER, serialization.PrivateFormat.PKCS8, serialization.NoEncryption())).decode("utf-8"))
        self.config["public_key"] = pub_p
        self.config["private_key"] = priv_p
        self._save_config()
        self.refresh_key_status()
        messagebox.showinfo(self.t("msg_info"), self.t("ok_rsa_gen").format(pub_p, priv_p))

    def generate_aes_action(self):
        dst = filedialog.asksaveasfilename(initialdir=APP_DIR, initialfile="aes.key", defaultextension=".key")
        if not dst:
            return
        with open(dst, "w", encoding="utf-8") as f:
            f.write(base64.b64encode(AESGCM.generate_key(bit_length=256)).decode("utf-8"))
        self.config["aes_key"] = dst
        self._save_config()
        self.refresh_key_status()
        messagebox.showinfo(self.t("msg_info"), self.t("ok_aes_gen").format(dst))

    def select_key_action(self, cfg_key):
        src = filedialog.askopenfilename(filetypes=[("Key files", "*.key"), ("All files", "*.*")])
        if not src:
            return
        self.config[cfg_key] = src
        self._save_config()
        self.refresh_key_status()
        messagebox.showinfo(self.t("msg_info"), self.t("ok_key_sel").format(src))

    def paste_text(self):
        try:
            txt = self.root.clipboard_get()
            self.input_text.delete("1.0", tk.END)
            self.input_text.insert("1.0", txt)
        except tk.TclError:
            pass

    def copy_result(self):
        res = self.output_text.get("1.0", tk.END).strip()
        if res:
            self.root.clipboard_clear()
            self.root.clipboard_append(res)
            messagebox.showinfo(self.t("msg_info"), self.t("ok_copy"))

    def _enc_rsa(self, data: bytes) -> bytes:
        pub = serialization.load_der_public_key(self._get_key_b64("public_key", "public.key"))
        sk = AESGCM.generate_key(bit_length=256)
        nonce = os.urandom(12)
        enc_sk = pub.encrypt(sk, padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
        return b"SHFHYB" + enc_sk + nonce + AESGCM(sk).encrypt(nonce, data, None)

    def _dec_rsa(self, blob: bytes) -> bytes:
        priv = serialization.load_der_private_key(self._get_key_b64("private_key", "private.key"), password=None)
        if not blob.startswith(b"SHFHYB") or len(blob) < 274:
            raise ValueError("Invalid RSA header")
        sk = priv.decrypt(blob[6:262], padding.OAEP(mgf=padding.MGF1(algorithm=hashes.SHA256()), algorithm=hashes.SHA256(), label=None))
        return AESGCM(sk).decrypt(blob[262:274], blob[274:], None)

    def _enc_aes(self, data: bytes) -> bytes:
        key = self._get_key_b64("aes_key", "aes.key")
        nonce = os.urandom(12)
        return nonce + AESGCM(key).encrypt(nonce, data, None)

    def _dec_aes(self, blob: bytes) -> bytes:
        key = self._get_key_b64("aes_key", "aes.key")
        return AESGCM(key).decrypt(blob[:12], blob[12:], None)

    def encrypt_text_action(self):
        raw_txt = self.input_text.get("1.0", tk.END).strip()
        if not raw_txt:
            messagebox.showwarning(self.t("msg_warn"), self.t("err_empty"))
            return
        try:
            data = raw_txt.encode("utf-8")
            mode = self.algo_var.get()
            if mode == "RSA":
                out = self._enc_rsa(data)
            elif mode == "AES":
                out = self._enc_aes(data)
            elif mode == "RSA_AES":
                out = self._enc_aes(self._enc_rsa(data))
            else:
                out = self._enc_rsa(self._enc_aes(data))

            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, base64.b64encode(out).decode("utf-8"))
        except Exception as e:
            messagebox.showerror(self.t("msg_err"), str(e))

    def decrypt_text_action(self):
        raw_in = self.input_text.get("1.0", tk.END).strip()
        if not raw_in:
            messagebox.showwarning(self.t("msg_warn"), self.t("err_empty"))
            return
        try:
            blob = base64.b64decode(raw_in)
            mode = self.algo_var.get()
            if mode == "RSA":
                plain = self._dec_rsa(blob)
            elif mode == "AES":
                plain = self._dec_aes(blob)
            elif mode == "RSA_AES":
                plain = self._dec_rsa(self._dec_aes(blob))
            else:
                plain = self._dec_aes(self._dec_rsa(blob))

            self.output_text.delete("1.0", tk.END)
            self.output_text.insert(tk.END, plain.decode("utf-8"))
        except FileNotFoundError as e:
            messagebox.showerror(self.t("msg_err"), str(e))
        except Exception:
            messagebox.showerror(self.t("msg_err"), self.t("err_dec"))

    def show_about(self):
        win = tk.Toplevel(self.root)
        win.title(self.t("about_title"))
        win.geometry("410x260")
        win.resizable(False, False)
        win.configure(bg="#F3F4F6")
        win.transient(self.root)
        win.grab_set()
        self._apply_window_icon(win)

        box = ttk.Frame(win, padding=20)
        box.pack(fill="both", expand=True)

        icon_file = resource_path("icon.ico")
        if os.path.exists(icon_file):
            try:
                from PIL import Image, ImageTk
                img = Image.open(icon_file).resize((48, 48))
                self._about_img = ImageTk.PhotoImage(img)
                ttk.Label(box, image=self._about_img).pack(pady=(0, 8))
            except Exception:
                pass

        ttk.Label(box, text="Shifratio Lite 1.2", font=("Segoe UI", 14, "bold")).pack()
        ttk.Label(box, text=self.t("about_ver"), font=("Segoe UI", 9), foreground="#0F766E").pack(pady=(2, 8))
        ttk.Label(box, text=self.t("about_desc"), wraplength=360, justify="center").pack(pady=(0, 14))
        ttk.Button(box, text=self.t("btn_close"), command=win.destroy).pack()

if __name__ == "__main__":
    root = tk.Tk()
    app = ShifratioLiteApp(root)
    root.mainloop()
