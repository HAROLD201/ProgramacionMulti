
import tkinter as tk
from tkinter import messagebox, ttk

from conexion import Conexion
from dueno import Dueno


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Registro de Mascotas")
        self.geometry("420x320")
        self.db = None
        self.dueno = None

        self._crear_menu()
        self._crear_botones()

    def _crear_menu(self):
        barra = tk.Menu(self)

        archivo = tk.Menu(barra, tearoff=0)
        archivo.add_command(
            label="Probar conexion",
            command=self.probar_conexion
        )
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Archivo", menu=archivo)

        gestion = tk.Menu(barra, tearoff=0)
        gestion.add_command(label="Duenos", command=self.abrir_duenos)
        gestion.add_command(
            label="Mascotas",
            command=lambda: self.pronto("Mascotas")
        )
        gestion.add_command(
            label="Vacunas",
            command=lambda: self.pronto("Vacunas")
        )
        barra.add_cascade(label="Gestion", menu=gestion)

        reportes = tk.Menu(barra, tearoff=0)
        reportes.add_command(
            label="Mascotas de un dueno con vacunas",
            command=lambda: self.pronto("Reporte")
        )
        barra.add_cascade(label="Reportes", menu=reportes)

        self.config(menu=barra)

    def _crear_botones(self):
        tk.Label(
            self,
            text="Registro de Mascotas",
            font=("Arial", 16, "bold")
        ).pack(pady=15)

        for texto, nombre in [
            ("Duenos", "Duenos"),
            ("Mascotas", "Mascotas"),
            ("Vacunas", "Vacunas"),
            ("Reporte", "Reporte"),
        ]:
            tk.Button(
                self,
                text=texto,
                width=22,
                command=lambda n=nombre: self.abrir_duenos()
                if n == "Duenos" else self.pronto(n)
            ).pack(pady=4)

        tk.Button(
            self,
            text="Probar conexion",
            width=22,
            command=self.probar_conexion
        ).pack(pady=10)

    def probar_conexion(self):
        try:
            if self.db is None:
                self.db = Conexion()

            self.db.conectar()

            self.dueno = Dueno(self.db)

            messagebox.showinfo(
                "Conexion",
                "Conexion exitosa a la base de datos."
            )

        except Exception as e:
            messagebox.showerror(
                "Conexion",
                f"No se pudo conectar:\n{e}"
            )

    def abrir_duenos(self):
        try:
            if self.db is None:
                self.db = Conexion()
                self.db.conectar()

            if self.dueno is None:
                self.dueno = Dueno(self.db)

            ventana = tk.Toplevel(self)
            ventana.title("Gestion de Duenos")
            ventana.geometry("700x400")

            tk.Label(
                ventana,
                text="Listado de Duenos",
                font=("Arial", 16, "bold")
            ).pack(pady=15)

            tabla = ttk.Treeview(
                ventana,
                columns=("id", "nombre", "telefono", "direccion"),
                show="headings"
            )

            tabla.heading("id", text="ID")
            tabla.heading("nombre", text="Nombre")
            tabla.heading("telefono", text="Telefono")
            tabla.heading("direccion", text="Direccion")

            tabla.pack(fill="both", expand=True, padx=10, pady=10)

            for fila in self.dueno.listar():
                tabla.insert("", "end", values=fila)

        except Exception as e:
            messagebox.showerror(
                "Error",
                f"No se pudo abrir la pantalla de duenos:\n{e}"
            )

    def pronto(self, nombre):
        messagebox.showinfo(
            nombre,
            f"La pantalla de {nombre} se implementa en la semana 2."
        )


if __name__ == "__main__":
    App().mainloop()
