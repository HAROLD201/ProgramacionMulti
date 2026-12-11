import tkinter as tk
from tkinter import ttk, messagebox
from conexion import Conexion
from dueno import Dueno
from mascotas import VentanaMascotas
from vacunas import VentanaVacunas, ConexionDB
from reportes import VentanaReporte


class App:
    def __init__(self, ventana):
        self.ventana = ventana
        self.ventana.title("Registro de Mascotas")
        self.ventana.geometry("400x350")
        self.ventana.resizable(False, False)

        self.db = None
        self.db_vacunas = None
        self.dueno = None

        self.ventana.protocol("WM_DELETE_WINDOW", self.cerrar)

        tk.Label(
            ventana,
            text="REGISTRO DE MASCOTAS",
            font=("Arial", 18, "bold")
        ).pack(pady=25)

        tk.Button(
            ventana,
            text="Gestionar Duenos",
            width=25,
            command=self.abrir_duenos
        ).pack(pady=8)

        tk.Button(
            ventana,
            text="Gestionar Mascotas",
            width=25,
            command=self.abrir_mascotas
        ).pack(pady=8)

        tk.Button(
            ventana,
            text="Gestionar Vacunas",
            width=25,
            command=self.abrir_vacunas
        ).pack(pady=8)

        tk.Button(
            ventana,
            text="Generar Reporte",
            width=25,
            command=self.abrir_reportes
        ).pack(pady=8)

        tk.Button(
            ventana,
            text="Probar Conexion",
            width=25,
            command=self.probar_conexion
        ).pack(pady=8)

    def obtener_dueno(self):
        if self.db is None:
            self.db = Conexion()

        self.db.conectar()

        if self.dueno is None:
            self.dueno = Dueno(self.db)

        return self.dueno

    def obtener_conexion_vacunas(self):
        if self.db_vacunas is None:
            self.db_vacunas = ConexionDB()
        return self.db_vacunas

    def abrir_mascotas(self):
        try:
            self.obtener_dueno()
            VentanaMascotas(self.ventana, self.db)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def probar_conexion(self):
        try:
            self.obtener_dueno().listar()
            messagebox.showinfo(
                "Conexion",
                "Conexion exitosa a Hostinger."
            )
        except Exception as e:
            messagebox.showerror("Error", str(e))       
    
    def abrir_vacunas(self):
        try:
            conexion_db = self.obtener_conexion_vacunas()
            VentanaVacunas(self.ventana, conexion_db)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def abrir_reportes(self):
        try:
            conexion_db = self.obtener_conexion_vacunas()
            VentanaReporte(self.ventana, conexion_db)
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def abrir_duenos(self):
        try:
            modelo = self.obtener_dueno()

            ventana = tk.Toplevel(self.ventana)
            ventana.title("Gestion de Duenos")
            ventana.geometry("850x550")

            tk.Label(
                ventana,
                text="GESTION DE DUENOS",
                font=("Arial", 17, "bold")
            ).pack(pady=10)

            formulario = tk.Frame(ventana)
            formulario.pack(pady=10)

            tk.Label(formulario, text="Nombre:").grid(row=0, column=0, padx=5, pady=5)
            tk.Label(formulario, text="Telefono:").grid(row=1, column=0, padx=5, pady=5)
            tk.Label(formulario, text="Direccion:").grid(row=2, column=0, padx=5, pady=5)

            nombre = tk.Entry(formulario, width=40)
            telefono = tk.Entry(formulario, width=40)
            direccion = tk.Entry(formulario, width=40)

            nombre.grid(row=0, column=1, padx=5, pady=5)
            telefono.grid(row=1, column=1, padx=5, pady=5)
            direccion.grid(row=2, column=1, padx=5, pady=5)

            tabla = ttk.Treeview(
                ventana,
                columns=("id", "nombre", "telefono", "direccion"),
                show="headings"
            )

            tabla.heading("id", text="ID")
            tabla.heading("nombre", text="Nombre")
            tabla.heading("telefono", text="Telefono")
            tabla.heading("direccion", text="Direccion")

            tabla.column("id", width=50, anchor="center")
            tabla.column("nombre", width=180)
            tabla.column("telefono", width=130)
            tabla.column("direccion", width=350)

            tabla.pack(fill="both", expand=True, padx=10, pady=10)

            seleccionado = [None]

            def cargar():
                tabla.delete(*tabla.get_children())

                for fila in modelo.listar():
                    tabla.insert("", "end", values=fila)

            def limpiar():
                seleccionado[0] = None
                nombre.delete(0, tk.END)
                telefono.delete(0, tk.END)
                direccion.delete(0, tk.END)
                tabla.selection_remove(tabla.selection())

            def seleccionar(event):
                seleccion = tabla.selection()

                if not seleccion:
                    return

                fila = tabla.item(seleccion[0], "values")
                seleccionado[0] = fila[0]

                limpiar_campos = (
                    (nombre, fila[1]),
                    (telefono, fila[2]),
                    (direccion, fila[3])
                )

                for entrada, valor in limpiar_campos:
                    entrada.delete(0, tk.END)
                    entrada.insert(0, valor)

            def validar():
                datos = (
                    nombre.get().strip(),
                    telefono.get().strip(),
                    direccion.get().strip()
                )

                if not all(datos):
                    messagebox.showwarning(
                        "Aviso",
                        "Todos los campos son obligatorios.",
                        parent=ventana
                    )
                    return None

                numero = datos[1].replace("-", "").replace("+", "").replace(" ", "")

                if not numero.isdigit():
                    messagebox.showwarning(
                        "Aviso",
                        "El telefono debe contener solamente numeros.",
                        parent=ventana
                    )
                    return None

                return datos

            def agregar():
                datos = validar()

                if datos is None:
                    return

                try:
                    modelo.agregar(*datos)
                    messagebox.showinfo(
                        "Registro",
                        "Dueno agregado correctamente.",
                        parent=ventana
                    )
                    cargar()
                    limpiar()
                except Exception as e:
                    messagebox.showerror("Error", str(e), parent=ventana)

            def modificar():
                if seleccionado[0] is None:
                    messagebox.showwarning(
                        "Aviso",
                        "Selecciona un dueno.",
                        parent=ventana
                    )
                    return

                datos = validar()

                if datos is None:
                    return

                try:
                    resultado = modelo.modificar(seleccionado[0], *datos)

                    if resultado:
                        messagebox.showinfo(
                            "Actualizacion",
                            "Dueno modificado correctamente.",
                            parent=ventana
                        )
                    else:
                        messagebox.showinfo(
                            "Actualizacion",
                            "No se realizaron cambios.",
                            parent=ventana
                        )

                    cargar()
                    limpiar()

                except Exception as e:
                    messagebox.showerror("Error", str(e), parent=ventana)

            def eliminar():
                if seleccionado[0] is None:
                    messagebox.showwarning(
                        "Aviso",
                        "Selecciona un dueno.",
                        parent=ventana
                    )
                    return

                confirmar = messagebox.askyesno(
                    "Confirmar",
                    "¿Deseas eliminar este dueno?",
                    parent=ventana
                )

                if not confirmar:
                    return

                try:
                    ok, mensaje = modelo.eliminar(seleccionado[0])

                    if ok:
                        messagebox.showinfo("Eliminacion", mensaje, parent=ventana)
                        cargar()
                        limpiar()
                    else:
                        messagebox.showwarning("Aviso", mensaje, parent=ventana)

                except Exception as e:
                    messagebox.showerror("Error", str(e), parent=ventana)

            tabla.bind("<<TreeviewSelect>>", seleccionar)

            botones = tk.Frame(ventana)
            botones.pack(pady=10)

            tk.Button(
                botones,
                text="Agregar",
                width=15,
                command=agregar
            ).grid(row=0, column=0, padx=5)

            tk.Button(
                botones,
                text="Modificar",
                width=15,
                command=modificar
            ).grid(row=0, column=1, padx=5)

            tk.Button(
                botones,
                text="Eliminar",
                width=15,
                command=eliminar
            ).grid(row=0, column=2, padx=5)

            tk.Button(
                botones,
                text="Limpiar",
                width=15,
                command=limpiar
            ).grid(row=0, column=3, padx=5)

            cargar()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def pronto(self, nombre):
        messagebox.showinfo(
            nombre,
            "Esta pantalla todavia no esta implementada."
        )

    def cerrar(self):
        if self.db is not None:
            self.db.cerrar()

        self.ventana.destroy()


if __name__ == "__main__":
    ventana = tk.Tk()
    app = App(ventana)
    ventana.mainloop()

    