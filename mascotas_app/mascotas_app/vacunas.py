from datetime import datetime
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


class Vacuna:
    def __init__(self, conexion_db):
        self.db = conexion_db

    def obtener_mascotas_combo(self):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = "SELECT id, CONCAT(nombre, ' (', especie, ')') FROM mascotas ORDER BY nombre"
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados

    def consultar_todas(self):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = """
            SELECT v.id, v.nombre_vacuna, v.fecha, v.proxima_dosis,
                   m.nombre AS mascota, v.id_mascota
            FROM vacunas v
            INNER JOIN mascotas m ON v.id_mascota = m.id
            ORDER BY v.fecha DESC
        """
        cursor.execute(sql)
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        return resultados

    def agregar(self, nombre_vacuna, fecha, proxima_dosis, id_mascota):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = """
            INSERT INTO vacunas (nombre_vacuna, fecha, proxima_dosis, id_mascota)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(sql, (nombre_vacuna, fecha, proxima_dosis, id_mascota))
        conn.commit()
        cursor.close()
        conn.close()

    def modificar(self, id_vacuna, nombre_vacuna, fecha, proxima_dosis, id_mascota):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = """
            UPDATE vacunas
            SET nombre_vacuna = %s, fecha = %s, proxima_dosis = %s, id_mascota = %s
            WHERE id = %s
        """
        cursor.execute(sql, (nombre_vacuna, fecha, proxima_dosis, id_mascota, id_vacuna))
        conn.commit()
        cursor.close()
        conn.close()

    def eliminar(self, id_vacuna):
        conn = self.db.conectar()
        cursor = conn.cursor()
        sql = "DELETE FROM vacunas WHERE id = %s"
        cursor.execute(sql, (id_vacuna,))
        conn.commit()
        cursor.close()
        conn.close()


class VentanaVacunas:
    def __init__(self, master=None, conexion_db=None):
        self.ventana = tk.Toplevel(master) if master else tk.Tk()
        self.ventana.title("Vacunas")
        self.ventana.geometry("780x480")
        self.ventana.resizable(False, False)

        self.modelo = Vacuna(conexion_db) if conexion_db else None
        self.id_seleccionado = None
        self.mapa_mascotas = {}

        self._crear_widgets()
        if self.modelo:
            self._cargar_combobox_mascotas()
            self._cargar_tabla()

    def _crear_widgets(self):
        frame_form = ttk.LabelFrame(self.ventana, text="Registro de Vacunas", padding=15)
        frame_form.pack(fill="x", padx=15, pady=10)

        ttk.Label(frame_form, text="Nombre Vacuna:").grid(row=0, column=0, sticky="w", pady=5)
        self.txt_nombre = ttk.Entry(frame_form, width=28)
        self.txt_nombre.grid(row=0, column=1, padx=10, pady=5)

        ttk.Label(frame_form, text="Mascota:").grid(row=0, column=2, sticky="w", pady=5)
        self.cb_mascota = ttk.Combobox(frame_form, width=28, state="readonly")
        self.cb_mascota.grid(row=0, column=3, padx=10, pady=5)

        ttk.Label(frame_form, text="Fecha (AAAA-MM-DD):").grid(row=1, column=0, sticky="w", pady=5)
        self.txt_fecha = ttk.Entry(frame_form, width=28)
        self.txt_fecha.grid(row=1, column=1, padx=10, pady=5)

        ttk.Label(frame_form, text="Próx. Dosis (AAAA-MM-DD):").grid(row=1, column=2, sticky="w", pady=5)
        self.txt_proxima = ttk.Entry(frame_form, width=28)
        self.txt_proxima.grid(row=1, column=3, padx=10, pady=5)

        frame_botones = ttk.Frame(self.ventana)
        frame_botones.pack(fill="x", padx=15, pady=5)

        ttk.Button(frame_botones, text="Agregar", command=self._agregar).pack(side="left", padx=5)
        ttk.Button(frame_botones, text="Modificar", command=self._modificar).pack(side="left", padx=5)
        ttk.Button(frame_botones, text="Eliminar", command=self._eliminar).pack(side="left", padx=5)
        ttk.Button(frame_botones, text="Limpiar", command=self._limpiar_campos).pack(side="left", padx=5)

        frame_tabla = ttk.Frame(self.ventana)
        frame_tabla.pack(fill="both", expand=True, padx=15, pady=10)

        columnas = ("id", "vacuna", "fecha", "proxima", "mascota")
        self.tree = ttk.Treeview(frame_tabla, columns=columnas, show="headings", height=12)

        self.tree.heading("id", text="ID")
        self.tree.heading("vacuna", text="Vacuna")
        self.tree.heading("fecha", text="Fecha")
        self.tree.heading("proxima", text="Próxima Dosis")
        self.tree.heading("mascota", text="Mascota")

        self.tree.column("id", width=50, anchor="center")
        self.tree.column("vacuna", width=180)
        self.tree.column("fecha", width=130, anchor="center")
        self.tree.column("proxima", width=130, anchor="center")
        self.tree.column("mascota", width=210)

        scrollbar = ttk.Scrollbar(frame_tabla, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._seleccionar_fila)

    def _cargar_combobox_mascotas(self):
        try:
            mascotas = self.modelo.obtener_mascotas_combo()
            self.mapa_mascotas = {nombre: id_m for id_m, nombre in mascotas}
            self.cb_mascota["values"] = list(self.mapa_mascotas.keys())
        except Exception as e:
            messagebox.showerror("Error de BD", f"No se pudieron cargar las mascotas:\n{e}", parent=self.ventana)

    def _cargar_tabla(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            registros = self.modelo.consultar_todas()
            for fila in registros:
                self.tree.insert("", "end", values=(fila[0], fila[1], fila[2], fila[3], fila[4]))
        except Exception as e:
            messagebox.showerror("Error de BD", f"Error al consultar vacunas:\n{e}", parent=self.ventana)

    def _validar_fecha(self, fecha_str):
        try:
            datetime.strptime(fecha_str, "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def _validar_formulario(self):
        nombre = self.txt_nombre.get().strip()
        fecha = self.txt_fecha.get().strip()
        proxima = self.txt_proxima.get().strip()
        mascota_txt = self.cb_mascota.get().strip()

        if not nombre or not fecha or not proxima or not mascota_txt:
            messagebox.showwarning("Campos incompletos", "Todos los campos son obligatorios.", parent=self.ventana)
            return None

        if not self._validar_fecha(fecha) or not self._validar_fecha(proxima):
            messagebox.showwarning("Formato inválido", "Las fechas deben tener el formato AAAA-MM-DD (ej. 2026-12-06).", parent=self.ventana)
            return None

        id_mascota = self.mapa_mascotas.get(mascota_txt)
        return nombre, fecha, proxima, id_mascota

    def _agregar(self):
        datos = self._validar_formulario()
        if not datos:
            return
        try:
            self.modelo.agregar(*datos)
            messagebox.showinfo("Éxito", "Vacuna registrada.", parent=self.ventana)
            self._limpiar_campos()
            self._cargar_tabla()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar:\n{e}", parent=self.ventana)

    def _modificar(self):
        if not self.id_seleccionado:
            messagebox.showwarning("Selección requerida", "Selecciona una vacuna de la tabla.", parent=self.ventana)
            return

        datos = self._validar_formulario()
        if not datos:
            return

        try:
            self.modelo.modificar(self.id_seleccionado, *datos)
            messagebox.showinfo("Éxito", "Vacuna actualizada.", parent=self.ventana)
            self._limpiar_campos()
            self._cargar_tabla()
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo modificar:\n{e}", parent=self.ventana)

    def _eliminar(self):
        if not self.id_seleccionado:
            messagebox.showwarning("Selección requerida", "Selecciona una vacuna de la tabla.", parent=self.ventana)
            return

        if messagebox.askyesno("Confirmar", "¿Eliminar esta vacuna?", parent=self.ventana):
            try:
                self.modelo.eliminar(self.id_seleccionado)
                messagebox.showinfo("Éxito", "Vacuna eliminada.", parent=self.ventana)
                self._limpiar_campos()
                self._cargar_tabla()
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar:\n{e}", parent=self.ventana)

    def _seleccionar_fila(self, event):
        seleccion = self.tree.selection()
        if not seleccion:
            return

        valores = self.tree.item(seleccion[0], "values")
        self.id_seleccionado = valores[0]

        self.txt_nombre.delete(0, tk.END)
        self.txt_nombre.insert(0, valores[1])

        self.txt_fecha.delete(0, tk.END)
        self.txt_fecha.insert(0, valores[2])

        self.txt_proxima.delete(0, tk.END)
        self.txt_proxima.insert(0, valores[3])

        nombre_mascota = valores[4]
        for clave in self.mapa_mascotas.keys():
            if clave.startswith(nombre_mascota + " ("):
                self.cb_mascota.set(clave)
                break

    def _limpiar_campos(self):
        self.id_seleccionado = None
        self.txt_nombre.delete(0, tk.END)
        self.txt_fecha.delete(0, tk.END)
        self.txt_proxima.delete(0, tk.END)
        self.cb_mascota.set("")
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())


if __name__ == "__main__":
    db = ConexionDB()
    app = VentanaVacunas(None, db)
    app.ventana.mainloop()