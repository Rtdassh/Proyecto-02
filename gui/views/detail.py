import customtkinter as ctk
import tkinter as tk

from fat import find_fat_by_name, has_permission, now_iso
from docu_handler import read_full_content, create_blocks, delete_block_chain


class Detail(ctk.CTkFrame):
    def __init__(self, parent, state, app=None):
        super().__init__(parent)
        self.state = state
        self.app = app
        self._build()

    def _build(self):
        header = ctk.CTkFrame(self)
        header.pack(fill="x")
        self.meta_lbl = ctk.CTkLabel(header, text="Selecciona un archivo")
        self.meta_lbl.pack(side="left", padx=6, pady=6)
        self.save_btn = ctk.CTkButton(header, text="Guardar cambios", command=self._save, state="disabled")
        self.save_btn.pack(side="right", padx=6, pady=6)

        self.text = ctk.CTkTextbox(self, wrap="word")
        self.text.pack(fill="both", expand=True)
        self.text.configure(state="disabled")

    def update_display(self):
        self._update()

    def _update(self, _evt=None):
        name = self.state.selected_name
        self.text.configure(state="disabled")
        self.save_btn.configure(state="disabled")
        if not name:
            self.meta_lbl.configure(text="Selecciona un archivo")
            self.text.configure(state="normal")
            self.text.delete("1.0", "end")
            self.text.configure(state="disabled")
            return
        fat = find_fat_by_name(name)
        if not fat or fat.in_trash:
            return
        
        # Validar permiso de lectura primero
        can_read = has_permission(fat, self.state.current_user.name, "read")
        can_write = has_permission(fat, self.state.current_user.name, "write")
        
        self.meta_lbl.configure(text=f"Owner: {fat.owner} | Chars: {fat.total_chars} | Mod: {fat.modified_at}")
        self.text.configure(state="normal")
        self.text.delete("1.0", "end")
        
        if not can_read:
            # Sin permiso de lectura, mostrar mensaje de acceso denegado
            self.text.insert("1.0", "⛔ ACCESO DENEGADO ⛔\n\nNo tienes permiso de lectura para este archivo.\nContacta al propietario para solicitar acceso.")
            self.text.configure(state="disabled")
            self.save_btn.configure(state="disabled")
        else:
            # Con permiso de lectura, mostrar contenido
            content = read_full_content(fat.first_block_path)
            self.text.insert("1.0", content)
            # Si tiene permiso de escritura, permitir editar
            self.text.configure(state="normal" if can_write else "disabled")
            self.save_btn.configure(state="normal" if can_write else "disabled")

    def _save(self):
        name = self.state.selected_name
        if not name:
            return
        fat = find_fat_by_name(name)
        if not fat or fat.in_trash:
            return
        # Validar permiso de escritura antes de guardar
        if not has_permission(fat, self.state.current_user.name, "write"):
            from tkinter import messagebox
            messagebox.showerror("Error", "No tienes permiso de escritura para este archivo")
            return
        content = self.text.get("1.0", "end").rstrip("\n")
        first_path, _ = create_blocks(content)
        delete_block_chain(fat.first_block_path)
        fat.first_block_path = first_path
        fat.total_chars = len(content)
        fat.modified_at = now_iso()
        fat.save()
        if self.app:
            self.app.refresh_all()
        else:
            self._update()


