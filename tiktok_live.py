import os
import shutil
import subprocess
import tkinter as tk
import webbrowser
from tkinter import ttk, messagebox


TIKTOK_LIVE_URL = "https://livecenter.tiktok.com/producer"


def find_ffmpeg():
    candidates = []
    if getattr(__import__("sys"), "frozen", False):
        base = getattr(__import__("sys"), "_MEIPASS", "")
        candidates.append(os.path.join(base, "ffmpeg.exe"))
        candidates.append(os.path.join(os.path.dirname(__import__("sys").executable), "ffmpeg.exe"))
    candidates.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg.exe"))
    for candidate in candidates:
        if os.path.isfile(candidate):
            return candidate
    return shutil.which("ffmpeg")


class TikTokLiveWindow:
    """TikTok LIVE RTMP control window. Credentials are never persisted."""

    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("LA PAUTA RECORDER | TIKTOK LIVE")
        self.window.geometry("560x570")
        self.window.minsize(520, 540)
        self.window.configure(bg="#111418")
        self.process = None
        self.visible_key = False

        self._build()
        self.window.protocol("WM_DELETE_WINDOW", self.close)

    def _label(self, parent, text):
        tk.Label(parent, text=text, bg="#191e24", fg="#dce2e8",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=14, pady=(9, 3))

    def _build(self):
        header = tk.Frame(self.window, bg="#111418")
        header.pack(fill="x", padx=20, pady=16)
        tk.Label(header, text="TIKTOK LIVE", bg="#111418", fg="#42d6c5",
                 font=("Arial", 20, "bold")).pack(anchor="w")
        tk.Label(header, text="TRANSMITE DIRECTAMENTE DESDE LA PAUTA RECORDER",
                 bg="#111418", fg="#aab3bb", font=("Arial", 8, "bold")).pack(anchor="w")

        panel = tk.Frame(self.window, bg="#191e24")
        panel.pack(fill="both", expand=True, padx=18, pady=(0, 12))

        tk.Button(panel, text="1. INICIAR SESIÓN OFICIAL EN TIKTOK",
                  command=self.open_tiktok, bg="#20262d", fg="#ffffff",
                  activebackground="#303942", relief="flat",
                  font=("Arial", 9, "bold"), cursor="hand2").pack(
                      fill="x", padx=14, pady=(14, 4), ipady=8)
        tk.Label(panel,
                 text="Se abrirá TikTok en Chrome/navegador. Escribe allí tu usuario y contraseña; La Pauta nunca los recibe ni los guarda.",
                 bg="#191e24", fg="#aab3bb", wraplength=490,
                 justify="left", font=("Arial", 8)).pack(anchor="w", padx=14, pady=(3, 8))

        self._label(panel, "SERVIDOR RTMP DE TIKTOK")
        self.server_var = tk.StringVar()
        tk.Entry(panel, textvariable=self.server_var, bg="#20262d", fg="#ffffff",
                 insertbackground="#ffffff", relief="flat").pack(fill="x", padx=14, ipady=7)

        self._label(panel, "CLAVE DE TRANSMISIÓN (STREAM KEY)")
        keyrow = tk.Frame(panel, bg="#191e24")
        keyrow.pack(fill="x", padx=14)
        self.key_var = tk.StringVar()
        self.key_entry = tk.Entry(keyrow, textvariable=self.key_var, show="•",
                                  bg="#20262d", fg="#ffffff",
                                  insertbackground="#ffffff", relief="flat")
        self.key_entry.pack(side="left", fill="x", expand=True, ipady=7)
        self.show_button = tk.Button(keyrow, text="VER", command=self.toggle_key,
                                     bg="#303942", fg="#ffffff", relief="flat",
                                     font=("Arial", 8, "bold"))
        self.show_button.pack(side="left", padx=(6, 0), ipadx=8, ipady=4)

        self._label(panel, "MICRÓFONO / INTERFAZ (NOMBRE EXACTO DE WINDOWS)")
        self.audio_var = tk.StringVar()
        tk.Entry(panel, textvariable=self.audio_var, bg="#20262d", fg="#ffffff",
                 insertbackground="#ffffff", relief="flat").pack(fill="x", padx=14, ipady=7)
        tk.Label(panel, text="Opcional. Déjalo vacío para transmitir sin micrófono. El audio de escritorio se añadirá en una actualización posterior.",
                 bg="#191e24", fg="#aab3bb", wraplength=490, justify="left",
                 font=("Arial", 8)).pack(anchor="w", padx=14, pady=(4, 2))

        controls = tk.Frame(panel, bg="#191e24")
        controls.pack(fill="x", padx=14, pady=(12, 4))
        self.resolution_var = tk.StringVar(value="1280x720")
        self.fps_var = tk.StringVar(value="15")
        self.bitrate_var = tk.StringVar(value="1800k")
        ttk.Label(controls, text="Resolución").grid(row=0, column=0, sticky="w")
        ttk.Combobox(controls, textvariable=self.resolution_var,
                     values=("854x480", "1280x720", "1920x1080"),
                     state="readonly", width=12).grid(row=1, column=0, padx=(0, 12), sticky="w")
        ttk.Label(controls, text="FPS").grid(row=0, column=1, sticky="w")
        ttk.Combobox(controls, textvariable=self.fps_var, values=("10", "15", "24", "30"),
                     state="readonly", width=7).grid(row=1, column=1, padx=(0, 12), sticky="w")
        ttk.Label(controls, text="Bitrate").grid(row=0, column=2, sticky="w")
        ttk.Combobox(controls, textvariable=self.bitrate_var,
                     values=("800k", "1200k", "1800k", "2500k", "4000k"),
                     state="readonly", width=9).grid(row=1, column=2, sticky="w")

        actions = tk.Frame(panel, bg="#191e24")
        actions.pack(fill="x", padx=14, pady=(15, 8))
        self.start_button = tk.Button(actions, text="● INICIAR LIVE",
                                      command=self.start_stream, bg="#42d6c5",
                                      fg="#101719", relief="flat",
                                      font=("Arial", 10, "bold"), cursor="hand2")
        self.start_button.pack(side="left", fill="x", expand=True, ipady=9)
        self.stop_button = tk.Button(actions, text="■ DETENER",
                                     command=self.stop_stream, bg="#303942",
                                     fg="#ffffff", relief="flat",
                                     font=("Arial", 10, "bold"), state="disabled")
        self.stop_button.pack(side="left", fill="x", expand=True, padx=(8, 0), ipady=9)

        self.status_var = tk.StringVar(value="● LISTO — espera la clave RTMP de TikTok")
        tk.Label(panel, textvariable=self.status_var, bg="#191e24", fg="#42d6c5",
                 font=("Arial", 9, "bold"), wraplength=490).pack(anchor="w", padx=14, pady=(7, 12))

    def open_tiktok(self):
        webbrowser.open(TIKTOK_LIVE_URL)
        self.status_var.set("Abre TikTok, inicia sesión y copia el servidor RTMP y la clave si tu cuenta los tiene habilitados.")

    def toggle_key(self):
        self.visible_key = not self.visible_key
        self.key_entry.configure(show="" if self.visible_key else "•")
        self.show_button.configure(text="OCULTAR" if self.visible_key else "VER")

    def start_stream(self):
        if self.process and self.process.poll() is None:
            return
        ffmpeg = find_ffmpeg()
        if not ffmpeg:
            messagebox.showerror("FFmpeg", "No se encontró FFmpeg. La compilación debe incluir ffmpeg.exe.")
            return
        server = self.server_var.get().strip()
        key = self.key_var.get().strip()
        if not server.startswith(("rtmp://", "rtmps://")) or not key:
            messagebox.showwarning("Datos de TikTok", "Pega el servidor RTMP y la clave que TikTok te muestra en LIVE Center.")
            return
        if any(ch.isspace() for ch in server) or any(ch.isspace() for ch in key):
            messagebox.showwarning("Datos de TikTok", "El servidor y la clave RTMP no deben contener espacios.")
            return

        try:
            width, height = [int(v) for v in self.resolution_var.get().split("x")]
            fps = int(self.fps_var.get())
            bitrate = self.bitrate_var.get()
            target = server.rstrip("/") + "/" + key.lstrip("/")
            args = [ffmpeg, "-hide_banner", "-loglevel", "error",
                    "-f", "gdigrab", "-framerate", str(fps), "-draw_mouse", "1",
                    "-i", "desktop"]
            audio_device = self.audio_var.get().strip()
            if audio_device:
                args += ["-f", "dshow", "-i", "audio=" + audio_device]
            args += ["-vf", f"scale={width}:{height}:force_original_aspect_ratio=decrease,pad={width}:{height}:(ow-iw)/2:(oh-ih)/2",
                     "-c:v", "libx264", "-preset", "ultrafast", "-tune", "zerolatency",
                     "-pix_fmt", "yuv420p", "-r", str(fps), "-g", str(fps * 2),
                     "-b:v", bitrate, "-maxrate", bitrate,
                     "-bufsize", str(max(400, int(bitrate[:-1]) * 2)) + "k"]
            if audio_device:
                args += ["-c:a", "aac", "-b:a", "128k", "-ar", "44100", "-ac", "2"]
            args += ["-f", "flv", target]
            self.process = subprocess.Popen(args, stdin=subprocess.DEVNULL,
                                             stdout=subprocess.DEVNULL,
                                             stderr=subprocess.DEVNULL,
                                             creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            self.start_button.configure(state="disabled")
            self.stop_button.configure(state="normal")
            self.status_var.set("● CONECTANDO A TIKTOK LIVE…")
            self.window.after(1800, self.check_process)
        except Exception as error:
            self.process = None
            messagebox.showerror("No se pudo iniciar LIVE", str(error))

    def check_process(self):
        if not self.process:
            return
        code = self.process.poll()
        if code is None:
            self.status_var.set("● TRANSMISIÓN ACTIVA — usa DETENER para finalizar")
            self.window.after(2500, self.check_process)
            return
        self.process = None
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.status_var.set("La transmisión se cerró. Revisa servidor, clave, permisos y acceso LIVE de tu cuenta.")

    def stop_stream(self):
        if self.process and self.process.poll() is None:
            self.process.terminate()
            try:
                self.process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                self.process.kill()
        self.process = None
        self.start_button.configure(state="normal")
        self.stop_button.configure(state="disabled")
        self.status_var.set("Transmisión detenida.")

    def close(self):
        self.stop_stream()
        self.key_var.set("")
        self.window.destroy()
