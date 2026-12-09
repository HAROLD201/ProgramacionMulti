import tkinter as tk
from tkinter import messagebox, ttk
import mysql.connector

class ConexionDB:
    def __init__(self):
        self.host = "srv1934.hstgr.io"
        self.port = 3306
        self.user = "u768712027_mascotas"
        self.password = "Mascotas12345."
        self.database = "u768712027_mascotas"

    def conectar(self):
        return mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database
        )

class Reporte:
    def __init__(self, conexion_db):
        self.db = conexion_db

    def obtener_duenos(self):
        conn = self.db.conectar()
        cursor = conn.cursor()
        cursor.execute("SELECT id, nombre FROM duenos ORDER BY nombre")
        datos = cursor.fetchall()
        cursor.close()
        conn.close()
        return datos

    def consultar_reporte(self, id_dueno=None):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = """
            SELECT d.nombre, m.nombre, m.especie, v.nombre_vacuna, v.fecha, v.proxima_dosis
            FROM duenos d
            INNER JOIN mascotas m ON m.id_dueno = d.id
            LEFT JOIN vacunas v ON v.id_mascota = m.id
        """
        if id_dueno:
            sql += " WHERE d.id = %s ORDER BY d.nombre, m.nombre"
            cursor.execute(sql, (id_dueno,))
        else:
            sql += " ORDER BY d.nombre, m.nombre"
            cursor.execute(sql)

        datos = cursor.fetchall()
        cursor.close()
        conn.close()
        return datos

class VentanaReporte:
    def __init__(self, master=None, conexion_db=None):
        self.ventana = tk.Toplevel(master) if master else tk.Tk()
        self.ventana.title("Reporte Mascotas y Vacunas")
        self.ventana.geometry("850x450")

        self.modelo = Reporte(conexion_db) if conexion_db else None
        self.mapa_duenos = {}

        frame_filtro = tk.Frame(self.ventana)
        frame_filtro.pack(pady=10)

        tk.Label(frame_filtro, text="Dueno:").grid(row=0, column=0, padx=5)
        self.cb_dueno = ttk.Combobox(frame_filtro, width=30, state="readonly")
        self.cb_dueno.grid(row=0, column=1, padx=5)

        tk.Button(frame_filtro, text="Buscar", command=self.buscar).grid(row=0, column=2, padx=5)
        tk.Button(frame_filtro, text="Ver Todos", command=self.ver_todos).grid(row=0, column=3, padx=5)

        columnas = ("dueno", "mascota", "especie", "vacuna", "fecha", "proxima")
        self.tabla = ttk.Treeview(self.ventana, columns=columnas, show="headings", height=15)

        self.tabla.heading("dueno", text="Dueno")
        self.tabla.heading("mascota", text="Mascota")
        self.tabla.heading("especie", text="Especie")
        self.tabla.heading("vacuna", text="Vacuna")
        self.tabla.heading("fecha", text="Fecha")
        self.tabla.heading("proxima", text="Proxima Dosis")

        self.tabla.column("dueno", width=150)
        self.tabla.column("mascota", width=130)
        self.tabla.column("especie", width=100)
        self.tabla.column("vacuna", width=170)
        self.tabla.column("fecha", width=120, anchor="center")
        self.tabla.column("proxima", width=120, anchor="center")

        self.tabla.pack(fill="both", expand=True, padx=10, pady=10)

        if self.modelo:
            self.cargar_duenos()
            self.ver_todos()

    def cargar_duenos(self):
        try:
            duenos = self.modelo.obtener_duenos()
            self.mapa_duenos = {nombre: id_d for id_d, nombre in duenos}
            self.cb_dueno["values"] = list(self.mapa_duenos.keys())
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)

    def llenar_tabla(self, filas):
        self.tabla.delete(*self.tabla.get_children())
        for fila in filas:
            valores = [x if x is not None else "-" for x in fila]
            self.tabla.insert("", "end", values=valores)

    def buscar(self):
        nombre_dueno = self.cb_dueno.get()
        if not nombre_dueno:
            messagebox.showwarning("Aviso", "Selecciona un dueno.", parent=self.ventana)
            return

        try:
            id_dueno = self.mapa_duenos[nombre_dueno]
            filas = self.modelo.consultar_reporte(id_dueno)
            self.llenar_tabla(filas)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)

    def ver_todos(self):
        try:
            self.cb_dueno.set("")
            filas = self.modelo.consultar_reporte()
            self.llenar_tabla(filas)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)

if __name__ == "__main__":
    db = ConexionDB()
    app = VentanaReporte(None, db)
    app.ventana.mainloop()