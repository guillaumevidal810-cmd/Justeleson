#!/usr/bin/env python3
"""Juste le son — Convertisseur vidéo vers MP3"""

import customtkinter as ctk
from tkinter import filedialog, messagebox
import subprocess
import os
import sys
import threading
from pathlib import Path


# ── FFmpeg resolution ─────────────────────────────────────────────────────────

def get_ffmpeg_path():
    exe = "ffmpeg.exe" if sys.platform == "win32" else "ffmpeg"

    # Running as a PyInstaller bundle — binary is in the extracted temp dir
    if getattr(sys, "frozen", False):
        path = os.path.join(sys._MEIPASS, exe)
        if sys.platform != "win32":
            try:
                os.chmod(path, 0o755)
            except Exception:
                pass
        return path

    # Running as a plain script — look next to this file first, then PATH
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), exe)
    if os.path.exists(local):
        if sys.platform != "win32":
            try:
                os.chmod(local, 0o755)
            except Exception:
                pass
        return local

    return exe  # hope it's in PATH


def verify_ffmpeg():
    ffmpeg = get_ffmpeg_path()
    if getattr(sys, "frozen", False) and not os.path.exists(ffmpeg):
        messagebox.showerror(
            "Erreur critique",
            "Le moteur de conversion est introuvable.\n"
            "Veuillez contacter votre administrateur.",
        )
        sys.exit(1)
    return ffmpeg


# ── Helpers ───────────────────────────────────────────────────────────────────

def unique_output_path(folder: str, stem: str) -> str:
    """Return a path that does not already exist, appending (2), (3)… if needed."""
    candidate = os.path.join(folder, stem + ".mp3")
    if not os.path.exists(candidate):
        return candidate
    i = 2
    while True:
        candidate = os.path.join(folder, f"{stem} ({i}).mp3")
        if not os.path.exists(candidate):
            return candidate
        i += 1


def open_folder(path: str):
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.Popen(["open", path])
    else:
        subprocess.Popen(["xdg-open", path])


# ── Main application ──────────────────────────────────────────────────────────

class App(ctk.CTk):
    ACCENT   = "#4fc3f7"
    GREEN    = "#2e7d32"
    GREEN_HV = "#1b5e20"
    GREY     = "#37474f"
    GREY_HV  = "#263238"
    DIM      = "#546e7a"

    def __init__(self):
        super().__init__()

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.title("Juste le son")
        self.geometry("700x780")
        self.minsize(640, 700)
        self.resizable(True, True)

        self.files: list[str] = []
        self.output_dir: str | None = None
        self.converting = False
        self.ffmpeg = verify_ffmpeg()

        self._build_ui()

    # ── UI construction ───────────────────────────────────────────────────────

    def _build_ui(self):
        # Header
        header = ctk.CTkFrame(self, fg_color="#0d1117", corner_radius=0)
        header.pack(fill="x")

        ctk.CTkLabel(
            header,
            text="🎵  Juste le son",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color=self.ACCENT,
        ).pack(pady=(20, 4))

        ctk.CTkLabel(
            header,
            text="Convertisseur vidéo → MP3",
            font=ctk.CTkFont(size=13),
            text_color=self.DIM,
        ).pack(pady=(0, 20))

        # ── Step 1 ────────────────────────────────────────────────────────────
        self._label(self, "ÉTAPE 1  —  Ajouter des fichiers vidéo")

        s1 = ctk.CTkFrame(self)
        s1.pack(fill="x", padx=20, pady=(4, 12))

        self.file_box = ctk.CTkTextbox(
            s1, height=140, state="disabled",
            font=ctk.CTkFont(family="Courier New", size=12),
        )
        self.file_box.pack(fill="x", padx=12, pady=(12, 8))
        self._refresh_file_box()

        row = ctk.CTkFrame(s1, fg_color="transparent")
        row.pack(fill="x", padx=12, pady=(0, 12))

        ctk.CTkButton(
            row, text="＋  Ajouter des vidéos",
            command=self._add_files,
            width=200, height=40,
            font=ctk.CTkFont(size=13, weight="bold"),
        ).pack(side="left", padx=(0, 10))

        ctk.CTkButton(
            row, text="✕  Tout retirer",
            command=self._clear_files,
            width=140, height=40,
            fg_color=self.GREY, hover_color=self.GREY_HV,
        ).pack(side="left")

        self.count_lbl = ctk.CTkLabel(
            row, text="0 fichier(s)",
            text_color=self.DIM, font=ctk.CTkFont(size=12),
        )
        self.count_lbl.pack(side="right")

        # ── Step 2 ────────────────────────────────────────────────────────────
        self._label(self, "ÉTAPE 2  —  Choisir le dossier de destination")

        s2 = ctk.CTkFrame(self)
        s2.pack(fill="x", padx=20, pady=(4, 12))

        dest_row = ctk.CTkFrame(s2, fg_color="transparent")
        dest_row.pack(fill="x", padx=12, pady=14)

        self.dest_lbl = ctk.CTkLabel(
            dest_row,
            text="Aucun dossier sélectionné",
            text_color="#616161",
            font=ctk.CTkFont(size=12),
            anchor="w",
            wraplength=460,
        )
        self.dest_lbl.pack(side="left", fill="x", expand=True)

        ctk.CTkButton(
            dest_row, text="📁  Choisir…",
            command=self._choose_dest,
            width=150, height=40,
        ).pack(side="right")

        # ── Step 3 ────────────────────────────────────────────────────────────
        self._label(self, "ÉTAPE 3  —  Lancer la conversion")

        s3 = ctk.CTkFrame(self)
        s3.pack(fill="x", padx=20, pady=(4, 12))

        self.convert_btn = ctk.CTkButton(
            s3, text="CONVERTIR EN MP3",
            command=self._start_conversion,
            height=56, font=ctk.CTkFont(size=18, weight="bold"),
            fg_color=self.GREEN, hover_color=self.GREEN_HV,
        )
        self.convert_btn.pack(fill="x", padx=12, pady=(12, 8))

        self.progress_bar = ctk.CTkProgressBar(s3, height=12)
        self.progress_bar.pack(fill="x", padx=12, pady=(0, 6))
        self.progress_bar.set(0)

        self.progress_lbl = ctk.CTkLabel(
            s3, text="",
            text_color=self.DIM, font=ctk.CTkFont(size=12),
        )
        self.progress_lbl.pack(pady=(0, 10))

        # ── Results ───────────────────────────────────────────────────────────
        self._label(self, "Résultats")

        res_frame = ctk.CTkFrame(self)
        res_frame.pack(fill="both", expand=True, padx=20, pady=(4, 20))

        self.results_box = ctk.CTkTextbox(
            res_frame, state="disabled",
            font=ctk.CTkFont(family="Courier New", size=12),
        )
        self.results_box.pack(fill="both", expand=True, padx=12, pady=(12, 6))

        self.open_folder_btn = ctk.CTkButton(
            res_frame, text="📂  Ouvrir le dossier de destination",
            command=self._open_dest,
            height=34, fg_color=self.GREY, hover_color=self.GREY_HV,
            font=ctk.CTkFont(size=12),
            state="disabled",
        )
        self.open_folder_btn.pack(fill="x", padx=12, pady=(0, 12))

    def _label(self, parent, text: str):
        ctk.CTkLabel(
            parent, text=text,
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color=self.DIM, anchor="w",
        ).pack(fill="x", padx=26, pady=(10, 0))

    # ── Actions ───────────────────────────────────────────────────────────────

    def _add_files(self):
        paths = filedialog.askopenfilenames(
            title="Sélectionner des fichiers vidéo",
            filetypes=[
                (
                    "Fichiers vidéo",
                    "*.mp4 *.mov *.avi *.mkv *.wmv *.flv *.webm *.m4v "
                    "*.ts *.mts *.m2ts *.3gp *.ogv *.vob *.rm *.rmvb *.divx",
                ),
                ("Tous les fichiers", "*.*"),
            ],
        )
        for p in paths:
            if p not in self.files:
                self.files.append(p)
        self._refresh_file_box()

    def _clear_files(self):
        self.files = []
        self._refresh_file_box()

    def _refresh_file_box(self):
        self.file_box.configure(state="normal")
        self.file_box.delete("1.0", "end")
        if not self.files:
            self.file_box.insert(
                "end",
                '  Aucun fichier ajouté.\n  Cliquez sur "＋ Ajouter des vidéos" pour commencer.',
            )
        else:
            for i, f in enumerate(self.files, 1):
                self.file_box.insert("end", f"  {i:>2}.  {os.path.basename(f)}\n")
        self.file_box.configure(state="disabled")
        if hasattr(self, "count_lbl"):
            self.count_lbl.configure(text=f"{len(self.files)} fichier(s)")

    def _choose_dest(self):
        folder = filedialog.askdirectory(
            title="Choisir le dossier de destination pour les fichiers MP3"
        )
        if folder:
            self.output_dir = folder
            self.dest_lbl.configure(text=folder, text_color="white")

    def _open_dest(self):
        if self.output_dir:
            open_folder(self.output_dir)

    # ── Conversion ────────────────────────────────────────────────────────────

    def _start_conversion(self):
        if not self.files:
            messagebox.showwarning(
                "Aucun fichier",
                "Veuillez d'abord ajouter des fichiers vidéo.\n(Étape 1)",
            )
            return
        if not self.output_dir:
            messagebox.showwarning(
                "Aucune destination",
                "Veuillez choisir un dossier de destination.\n(Étape 2)",
            )
            return
        if self.converting:
            return

        self.converting = True
        self.convert_btn.configure(state="disabled", text="Conversion en cours…")
        self.open_folder_btn.configure(state="disabled")
        self.results_box.configure(state="normal")
        self.results_box.delete("1.0", "end")
        self.results_box.configure(state="disabled")
        self.progress_bar.set(0)
        self.progress_lbl.configure(text="")

        threading.Thread(target=self._run_conversion, daemon=True).start()

    def _run_conversion(self):
        total = len(self.files)
        success = 0
        errors = 0

        for i, video_path in enumerate(self.files):
            name = os.path.basename(video_path)
            stem = Path(video_path).stem
            out_path = unique_output_path(self.output_dir, stem)

            self._set_progress(i / total)
            self._set_status(f"Conversion : {name}  ({i + 1}/{total})")

            try:
                kwargs = {}
                if sys.platform == "win32":
                    kwargs["creationflags"] = 0x08000000  # CREATE_NO_WINDOW

                proc = subprocess.run(
                    [
                        self.ffmpeg, "-y", "-i", video_path,
                        "-vn",          # strip video
                        "-ar", "44100", # 44.1 kHz
                        "-ac", "2",     # stereo
                        "-b:a", "128k", # 128 kbps — good quality / small size
                        out_path,
                    ],
                    capture_output=True,
                    timeout=600,
                    **kwargs,
                )
                if proc.returncode == 0:
                    success += 1
                    self._add_result(f"✓  {name}\n       → {os.path.basename(out_path)}\n\n")
                else:
                    errors += 1
                    self._add_result(f"✗  {name}\n       Erreur de conversion\n\n")
            except subprocess.TimeoutExpired:
                errors += 1
                self._add_result(f"✗  {name}\n       Délai dépassé (>10 min)\n\n")
            except FileNotFoundError:
                errors += 1
                self._add_result(
                    f"✗  {name}\n       Moteur FFmpeg introuvable — contactez votre administrateur\n\n"
                )
            except Exception as e:
                errors += 1
                self._add_result(f"✗  {name}\n       Erreur : {e}\n\n")

        self._set_progress(1.0)

        if errors == 0:
            self._set_status(f"✓  Terminé — {success} fichier(s) converti(s) avec succès.")
            self.after(
                0,
                lambda: messagebox.showinfo(
                    "Conversion terminée ✓",
                    f"{success} fichier(s) MP3 créé(s) avec succès.\n\n"
                    f"Dossier de destination :\n{self.output_dir}",
                ),
            )
        else:
            self._set_status(
                f"Terminé — {success} succès, {errors} échec(s). Consultez les résultats ci-dessous."
            )
            self.after(
                0,
                lambda: messagebox.showwarning(
                    "Terminé avec des erreurs",
                    f"{success} fichier(s) converti(s).\n"
                    f"{errors} fichier(s) en échec.\n\n"
                    "Consultez la section « Résultats » pour le détail.",
                ),
            )

        self.converting = False
        self.after(0, lambda: self.convert_btn.configure(state="normal", text="CONVERTIR EN MP3"))
        if self.output_dir:
            self.after(0, lambda: self.open_folder_btn.configure(state="normal"))

    # ── Thread-safe UI helpers ────────────────────────────────────────────────

    def _set_progress(self, val: float):
        self.after(0, lambda: self.progress_bar.set(val))

    def _set_status(self, text: str):
        self.after(0, lambda: self.progress_lbl.configure(text=text))

    def _add_result(self, text: str):
        def _do():
            self.results_box.configure(state="normal")
            self.results_box.insert("end", text)
            self.results_box.see("end")
            self.results_box.configure(state="disabled")
        self.after(0, _do)


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = App()
    app.mainloop()
