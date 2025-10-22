import customtkinter as ctk

from fat import load_all_fats, find_fat_by_name, has_permission


class FileList(ctk.CTkFrame):
    def __init__(self, parent, state, app=None):
        super().__init__(parent)
        self.state = state
        self.app = app
        self.file_buttons = {}  # Mapeo de nombre a botón
        self.selected_button = None
        self._build()
        self.refresh()

    def _build(self):
        controls = ctk.CTkFrame(self)
        controls.pack(fill="x", padx=4, pady=4)
        self.filter_var = ctk.StringVar(value="activos")
        ctk.CTkRadioButton(controls, text="Activos", variable=self.filter_var, value="activos", command=self._on_filter).pack(side="left", padx=4)
        ctk.CTkRadioButton(controls, text="Papelera", variable=self.filter_var, value="papelera", command=self._on_filter).pack(side="left", padx=4)

        # Usar CTkScrollableFrame en lugar de Listbox
        self.scrollable_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scrollable_frame.pack(fill="both", expand=True, padx=4, pady=4)

    def _on_filter(self):
        self.state.show_trash = self.filter_var.get() == "papelera"
        self.refresh()

    def refresh(self):
        # Limpiar botones existentes
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()
        self.file_buttons.clear()
        self.selected_button = None

        # Crear botones para cada archivo
        for fat in load_all_fats():
            if self.state.show_trash and not fat.in_trash:
                continue
            if not self.state.show_trash and fat.in_trash:
                continue
            
            btn = ctk.CTkButton(
                self.scrollable_frame,
                text=fat.file_name,
                anchor="w",
                fg_color="transparent",
                hover_color=("#3a7ebf", "#1f538d"),
                text_color=("#000000", "#dce4ee"),
                height=32,
                command=lambda name=fat.file_name: self._on_select(name)
            )
            btn.pack(fill="x", pady=2, padx=2)
            btn.bind("<Double-Button-1>", lambda evt, name=fat.file_name: self._on_open(name))
            self.file_buttons[fat.file_name] = btn

        # Restaurar selección si existe
        if self.state.selected_name and self.state.selected_name in self.file_buttons:
            self._highlight_button(self.file_buttons[self.state.selected_name])

    def _on_select(self, name):
        self.state.selected_name = name
        # Resaltar botón seleccionado
        if name in self.file_buttons:
            self._highlight_button(self.file_buttons[name])
        # Llamar a actualización del detalle si existe
        if self.app:
            try:
                self.app.detail.update_display()
            except Exception:
                pass

    def _highlight_button(self, button):
        # Quitar resaltado del botón anterior
        if self.selected_button:
            self.selected_button.configure(fg_color="transparent")
        # Resaltar nuevo botón
        button.configure(fg_color=("#3a7ebf", "#1f538d"))
        self.selected_button = button

    def _on_open(self, name):
        # Doble clic simplemente selecciona el archivo
        # El panel de detalles se encargará de mostrar "acceso denegado" si no hay permisos
        fat = find_fat_by_name(name)
        if not fat or fat.in_trash:
            from tkinter import messagebox
            messagebox.showwarning("Aviso", "El archivo no existe o está en papelera")
            return
        self.state.selected_name = name
        if self.app:
            try:
                self.app.detail.update_display()
            except Exception:
                pass


