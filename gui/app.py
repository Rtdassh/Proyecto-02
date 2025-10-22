import customtkinter as ctk
from tkinter import messagebox

from users import load_users, login
from docu_handler import ensure_storage
from .state import AppState
from .views.file_list import FileList
from .views.detail import Detail
from .views.toolbar import Toolbar


class FatApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("dark-blue")
        ensure_storage()
        self.app_state = AppState()
        self.title("Simulador FAT")
        self.geometry("1100x680")
        self._build()

    def _build(self):
        self.login_frame = ctk.CTkFrame(self)
        self.login_frame.pack(fill="both", expand=True)
        self._build_login(self.login_frame)

        self.main_frame = ctk.CTkFrame(self)
        # se mostrará tras login exitoso

    def _build_login(self, parent):
        container = ctk.CTkFrame(parent)
        container.pack(expand=True)
        title = ctk.CTkLabel(container, text="Inicio de sesión", font=("Segoe UI", 18, "bold"))
        title.grid(row=0, column=0, columnspan=2, pady=(10, 20))
        ctk.CTkLabel(container, text="Usuario").grid(row=1, column=0, sticky="e", padx=8, pady=6)
        ctk.CTkLabel(container, text="Contraseña").grid(row=2, column=0, sticky="e", padx=8, pady=6)
        self.user_entry = ctk.CTkEntry(container, width=300)
        self.pwd_entry = ctk.CTkEntry(container, show="*", width=300)
        self.user_entry.grid(row=1, column=1, sticky="w", pady=6, padx=(0, 20))
        self.pwd_entry.grid(row=2, column=1, sticky="w", pady=6, padx=(0, 20))
        btn = ctk.CTkButton(container, text="Entrar", command=self._do_login)
        btn.grid(row=3, column=0, columnspan=2, pady=(12, 6))
        container.columnconfigure(1, weight=1)
        self.user_entry.focus_set()

    def _do_login(self):
        users = load_users()
        u = (self.user_entry.get() or "").strip()
        p = (self.pwd_entry.get() or "").strip()
        user = login(users, u, p)
        if not user:
            messagebox.showerror("Error", "Credenciales inválidas")
            return
        self.app_state.current_user = user
        self._show_main()

    def _show_main(self):
        self.login_frame.pack_forget()
        self.main_frame.pack(fill="both", expand=True)
        self._clear_main()

        # Barra superior
        self.toolbar = Toolbar(self.main_frame, self.app_state, app=self)
        self.toolbar.pack(fill="x")

        # Contenido dividido en 2 columnas
        content = ctk.CTkFrame(self.main_frame)
        content.pack(fill="both", expand=True)
        content.grid_columnconfigure(0, weight=1)
        content.grid_columnconfigure(1, weight=3)
        content.grid_rowconfigure(0, weight=1)

        self.file_list = FileList(content, self.app_state, app=self)
        self.file_list.grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=8)

        self.detail = Detail(content, self.app_state, app=self)
        self.detail.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)

    def refresh_all(self):
        try:
            self.file_list.refresh()
        except Exception:
            pass
        try:
            self.detail.update_display()
        except Exception:
            pass

    def logout(self):
        # limpiar estado
        self.app_state.current_user = None
        self.app_state.selected_name = None
        self.app_state.show_trash = False
        try:
            self._clear_main()
            self.main_frame.pack_forget()
        except Exception:
            pass
        self.login_frame.pack(fill="both", expand=True)
        try:
            self.user_entry.delete(0, "end")
            self.pwd_entry.delete(0, "end")
            self.user_entry.focus_set()
        except Exception:
            pass

    def _clear_main(self):
        try:
            for child in list(self.main_frame.winfo_children()):
                try:
                    child.destroy()
                except Exception:
                    pass
        except Exception:
            pass


