import customtkinter as ctk
from tkinter import messagebox

from fat import find_fat_by_name, has_permission, now_iso
from docu_handler import create_blocks, delete_block_chain
from fat import FatEntry


class Toolbar(ctk.CTkFrame):
    def __init__(self, parent, state, app=None):
        super().__init__(parent)
        self.state = state
        self.app = app
        self._build()

    def _build(self):
        ctk.CTkButton(self, text="Crear", command=self._create).pack(side="left", padx=4, pady=4)
        ctk.CTkButton(self, text="Eliminar", command=self._delete).pack(side="left", padx=4, pady=4)
        ctk.CTkButton(self, text="Recuperar", command=self._recover).pack(side="left", padx=4, pady=4)
        ctk.CTkButton(self, text="Permisos", command=self._perms).pack(side="left", padx=4, pady=4)
        ctk.CTkButton(self, text="Refrescar", command=self._refresh).pack(side="left", padx=4, pady=4)
        ctk.CTkButton(self, text="Cerrar sesión", command=self._logout).pack(side="right", padx=4, pady=4)

    def _refresh(self):
        if self.app:
            self.app.refresh_all()

    def _logout(self):
        if self.app:
            self.app.logout()

    def _create(self):
        current = self.state.current_user
        if not current:
            return
        from ..dialogs import CreateDialog
        dlg = CreateDialog(self)
        self.winfo_toplevel().wait_window(dlg.top)
        if not dlg.result:
            return
        name, content = dlg.result
        existing = find_fat_by_name(name)
        if existing and not existing.in_trash:
            messagebox.showwarning("Aviso", "Ya existe un archivo activo con ese nombre")
            return
        first_path, _ = create_blocks(content)
        now = now_iso()
        fat = FatEntry(
            file_name=name,
            first_block_path=first_path,
            in_trash=False,
            total_chars=len(content),
            created_at=now,
            modified_at=now,
            deleted_at=None,
            owner=current.name,
            permissions={current.name: {"read": True, "write": True}},
        )
        fat.save()
        if self.app:
            self.app.refresh_all()

    # Edición directa se hace desde Detail; no hay botón Modificar

    def _delete(self):
        name = self.state.selected_name
        if not name:
            messagebox.showwarning("Aviso", "Selecciona un archivo primero")
            return
        fat = find_fat_by_name(name)
        if not fat or fat.in_trash:
            messagebox.showwarning("Aviso", "El archivo no existe o ya está en papelera")
            return
        current = self.state.current_user
        if current.name != fat.owner:
            messagebox.showerror("Error", "Solo el owner puede eliminar archivos")
            return
        fat.in_trash = True
        fat.deleted_at = now_iso()
        fat.save()
        if self.app:
            self.app.refresh_all()

    def _recover(self):
        name = self.state.selected_name
        if not name:
            messagebox.showwarning("Aviso", "Selecciona un archivo primero")
            return
        fat = find_fat_by_name(name)
        if not fat or not fat.in_trash:
            messagebox.showwarning("Aviso", "El archivo no existe o no está en papelera")
            return
        current = self.state.current_user
        if current.name != fat.owner:
            messagebox.showerror("Error", "Solo el owner puede recuperar archivos")
            return
        fat.in_trash = False
        fat.deleted_at = None
        fat.modified_at = now_iso()
        fat.save()
        if self.app:
            self.app.refresh_all()

    def _perms(self):
        from ..dialogs import PermissionsDialog
        name = self.state.selected_name
        if not name:
            messagebox.showwarning("Aviso", "Selecciona un archivo primero")
            return
        fat = find_fat_by_name(name)
        if not fat or fat.in_trash:
            messagebox.showwarning("Aviso", "El archivo no existe o está en papelera")
            return
        current = self.state.current_user
        if current.name != fat.owner:
            messagebox.showerror("Error", "Solo el owner puede cambiar permisos")
            return
        dlg = PermissionsDialog(self, fat)
        self.winfo_toplevel().wait_window(dlg.top)
        if self.app:
            self.app.refresh_all()


