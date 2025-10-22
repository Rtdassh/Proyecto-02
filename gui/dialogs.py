import customtkinter as ctk
from typing import Optional, Dict
from users import load_users


class LoginDialog:
    def __init__(self, parent):
        self.top = ctk.CTkToplevel(parent)
        self.top.title("Login")
        self.result: Optional[tuple[str, str]] = None
        self._build()
        self.top.grab_set()

    def _build(self):
        frm = ctk.CTkFrame(self.top)
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(frm, text="Usuario").grid(row=0, column=0, sticky="w")
        ctk.CTkLabel(frm, text="Contraseña").grid(row=1, column=0, sticky="w")
        self.user = ctk.CTkEntry(frm)
        self.pwd = ctk.CTkEntry(frm, show="*")
        self.user.grid(row=0, column=1, sticky="ew")
        self.pwd.grid(row=1, column=1, sticky="ew")
        frm.columnconfigure(1, weight=1)
        btns = ctk.CTkFrame(frm)
        btns.grid(row=2, column=0, columnspan=2, pady=(8, 0))
        ctk.CTkButton(btns, text="Aceptar", command=self._ok).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Cancelar", command=self.top.destroy).pack(side="left", padx=4)
        self.user.focus_set()

    def _ok(self):
        u = self.user.get().strip()
        p = self.pwd.get().strip()
        if u and p:
            self.result = (u, p)
        self.top.destroy()


class CreateDialog:
    def __init__(self, parent):
        self.top = ctk.CTkToplevel(parent)
        self.top.title("Crear archivo")
        self.result: Optional[tuple[str, str]] = None
        self._build()
        self.top.grab_set()

    def _build(self):
        frm = ctk.CTkFrame(self.top)
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(frm, text="Nombre").grid(row=0, column=0, sticky="e", padx=6, pady=6)
        self.name = ctk.CTkEntry(frm, width=280)
        self.name.grid(row=0, column=1, sticky="w", pady=6)
        ctk.CTkLabel(frm, text="Contenido").grid(row=1, column=0, sticky="ne", padx=6, pady=6)
        self.text = ctk.CTkTextbox(frm, width=480, height=240)
        self.text.grid(row=1, column=1, sticky="nsew", pady=6)
        frm.columnconfigure(1, weight=1)
        frm.rowconfigure(1, weight=1)
        btns = ctk.CTkFrame(frm)
        btns.grid(row=2, column=0, columnspan=2, pady=(10, 0))
        ctk.CTkButton(btns, text="Crear", command=self._ok).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Cancelar", command=self.top.destroy).pack(side="left", padx=4)

    def _ok(self):
        name = (self.name.get() or "").strip()
        content = (self.text.get("1.0", "end")).rstrip("\n")
        if name:
            self.result = (name, content)
        self.top.destroy()


class PermissionsDialog:
    def __init__(self, parent, fat_entry):
        self.top = ctk.CTkToplevel(parent)
        self.top.title("Gestión de Permisos")
        self.top.geometry("600x500")
        self.fat = fat_entry
        self.permission_widgets = {}  # usuario -> {read_var, write_var, frame}
        self.available_users = self._load_available_users()
        self._build()
        self.top.grab_set()

    def _load_available_users(self):
        """Cargar todos los usuarios del sistema desde users.txt"""
        users = load_users()
        return list(users.keys())

    def _build(self):
        frm = ctk.CTkFrame(self.top)
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Header
        header = ctk.CTkFrame(frm)
        header.pack(fill="x", pady=(0, 10))
        ctk.CTkLabel(header, text=f"Archivo: {self.fat.file_name}", font=("", 14, "bold")).pack(side="left")
        ctk.CTkLabel(header, text=f"Owner: {self.fat.owner}", font=("", 12)).pack(side="right")

        # Área de permisos existentes (scrollable)
        perms_label = ctk.CTkLabel(frm, text="Permisos Actuales:", anchor="w")
        perms_label.pack(fill="x", pady=(0, 5))
        
        self.perms_scrollable = ctk.CTkScrollableFrame(frm, height=250)
        self.perms_scrollable.pack(fill="both", expand=True, pady=(0, 10))

        # Cargar permisos existentes
        for user, perms in self.fat.permissions.items():
            self._add_permission_row(user, perms.get("read", False), perms.get("write", False))

        # Sección para agregar nuevo usuario
        add_section = ctk.CTkFrame(frm)
        add_section.pack(fill="x", pady=(10, 0))
        
        ctk.CTkLabel(add_section, text="Agregar Usuario:").pack(side="left", padx=(0, 10))
        
        # ComboBox con usuarios disponibles
        users_not_in_perms = [u for u in self.available_users if u not in self.fat.permissions]
        self.user_combo = ctk.CTkComboBox(add_section, values=users_not_in_perms if users_not_in_perms else ["No hay usuarios disponibles"], width=200)
        self.user_combo.pack(side="left", padx=5)
        if users_not_in_perms:
            self.user_combo.set(users_not_in_perms[0] if users_not_in_perms else "")
        
        ctk.CTkButton(add_section, text="Agregar", command=self._add_user, width=100).pack(side="left", padx=5)

        # Botones de acción
        btns = ctk.CTkFrame(frm)
        btns.pack(pady=(10, 0))
        ctk.CTkButton(btns, text="Guardar Cambios", command=self._save).pack(side="left", padx=4)
        ctk.CTkButton(btns, text="Cerrar", command=self.top.destroy).pack(side="left", padx=4)

    def _add_permission_row(self, user, read_val=False, write_val=False):
        """Agregar una fila de permisos para un usuario"""
        if user in self.permission_widgets:
            return  # Ya existe

        row = ctk.CTkFrame(self.perms_scrollable)
        row.pack(fill="x", pady=4, padx=2)

        # Nombre de usuario
        user_label = ctk.CTkLabel(row, text=user, width=150, anchor="w")
        user_label.pack(side="left", padx=5)

        # Checkboxes para permisos
        read_check = ctk.CTkCheckBox(row, text="Lectura", width=100)
        write_check = ctk.CTkCheckBox(row, text="Escritura", width=100)
        
        # Agregar lógica de dependencia entre permisos
        def on_read_change():
            """Cuando se desactiva lectura, desactivar escritura"""
            if read_check.get() == 0 and write_check.get() == 1:
                write_check.deselect()
        
        def on_write_change():
            """Cuando se activa escritura, activar lectura"""
            if write_check.get() == 1 and read_check.get() == 0:
                read_check.select()
        
        read_check.configure(command=on_read_change)
        write_check.configure(command=on_write_change)
        
        if read_val or user == self.fat.owner:
            read_check.select()
        if user == self.fat.owner:
            read_check.configure(state="disabled")
        read_check.pack(side="left", padx=5)

        if write_val or user == self.fat.owner:
            write_check.select()
        if user == self.fat.owner:
            write_check.configure(state="disabled")
        write_check.pack(side="left", padx=5)

        # Botón eliminar (solo si no es el owner)
        if user != self.fat.owner:
            remove_btn = ctk.CTkButton(row, text="Eliminar", width=80, command=lambda u=user: self._remove_user(u))
            remove_btn.pack(side="right", padx=5)

        self.permission_widgets[user] = {
            "read": read_check,
            "write": write_check,
            "frame": row
        }

    def _add_user(self):
        """Agregar un nuevo usuario a los permisos"""
        selected = self.user_combo.get()
        if not selected or selected == "No hay usuarios disponibles":
            return
        if selected in self.permission_widgets:
            return

        # Agregar fila de permisos
        self._add_permission_row(selected, read_val=False, write_val=False)

        # Actualizar combo box
        users_not_in_perms = [u for u in self.available_users if u not in self.permission_widgets]
        if users_not_in_perms:
            self.user_combo.configure(values=users_not_in_perms)
            self.user_combo.set(users_not_in_perms[0])
        else:
            self.user_combo.configure(values=["No hay usuarios disponibles"])
            self.user_combo.set("No hay usuarios disponibles")

    def _remove_user(self, user):
        """Eliminar un usuario de los permisos"""
        if user == self.fat.owner:
            return  # No se puede eliminar al owner
        
        if user in self.permission_widgets:
            self.permission_widgets[user]["frame"].destroy()
            del self.permission_widgets[user]

            # Actualizar combo box
            users_not_in_perms = [u for u in self.available_users if u not in self.permission_widgets]
            if users_not_in_perms:
                self.user_combo.configure(values=users_not_in_perms)
                self.user_combo.set(users_not_in_perms[0])
            else:
                self.user_combo.configure(values=["No hay usuarios disponibles"])
                self.user_combo.set("No hay usuarios disponibles")

    def _save(self):
        """Guardar todos los permisos"""
        new_permissions: Dict[str, Dict[str, bool]] = {}
        
        for user, widgets in self.permission_widgets.items():
            if user == self.fat.owner:
                # Owner siempre tiene todos los permisos
                new_permissions[user] = {"read": True, "write": True}
            else:
                read_val = widgets["read"].get() == 1  # CTkCheckBox devuelve 1 o 0
                write_val = widgets["write"].get() == 1
                
                # Validación: Si tiene permiso de escritura, DEBE tener permiso de lectura
                if write_val and not read_val:
                    read_val = True
                
                new_permissions[user] = {"read": read_val, "write": write_val}

        self.fat.permissions = new_permissions
        self.fat.save()
        self.top.destroy()


