from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk
from mysql.connector import IntegrityError
class Mascota:
    def __init__(self, db):
        self.db = db

    def listar(self):
        return self.db.consultar(
            """
            SELECT m.id, m.nombre, m.especie, m.raza, m.fecha_nacimiento,
                   d.nombre AS dueno, m.id_dueno
            FROM mascotas m
            INNER JOIN duenos d ON m.id_dueno = d.id
            ORDER BY m.id
            """
        )

    def listar_duenos_combo(self):
        return self.db.consultar("SELECT id, nombre FROM duenos ORDER BY nombre")

    def agregar(self, nombre, especie, raza, fecha_nacimiento, id_dueno):
        return self.db.ejecutar(
            """
            INSERT INTO mascotas (nombre, especie, raza, fecha_nacimiento, id_dueno)
            VALUES (%s, %s, %s, %s, %s)
            """,
            (nombre, especie, raza, fecha_nacimiento, id_dueno)
        )

    def modificar(self, id_mascota, nombre, especie, raza, fecha_nacimiento, id_dueno):
        return self.db.ejecutar(
            """
            UPDATE mascotas
            SET nombre=%s, especie=%s, raza=%s, fecha_nacimiento=%s, id_dueno=%s
            WHERE id=%s
            """,
            (nombre, especie, raza, fecha_nacimiento, id_dueno, id_mascota)
        )

    def eliminar(self, id_mascota):
        try:
            resultado = self.db.ejecutar(
                "DELETE FROM mascotas WHERE id=%s",
                (id_mascota,)
            )

            if resultado:
                return True, "Mascota eliminada correctamente."

            return False, "La mascota no existe."

        except IntegrityError:
            return False, "No se puede eliminar porque tiene vacunas registradas."


class VentanaMascotas:
    def __init__(self, master, db):
        self.modelo = Mascota(db)
        self.id_seleccionado = None
        self.mapa_duenos = {}

        self.ventana = tk.Toplevel(master)
        self.ventana.title("Gestion de Mascotas")
        self.ventana.geometry("900x560")

        self._crear_widgets()
        self._cargar_duenos()
        self._cargar_tabla()

    def _crear_widgets(self):
        tk.Label(
            self.ventana,
            text="GESTION DE MASCOTAS",
            font=("Arial", 17, "bold")
        ).pack(pady=10)

        form = tk.Frame(self.ventana)
        form.pack(pady=10)

        tk.Label(form, text="Nombre:").grid(row=0, column=0, padx=5, pady=5, sticky="e")
        self.txt_nombre = tk.Entry(form, width=30)
        self.txt_nombre.grid(row=0, column=1, padx=5, pady=5)

        tk.Label(form, text="Especie:").grid(row=0, column=2, padx=5, pady=5, sticky="e")
        self.txt_especie = tk.Entry(form, width=30)
        self.txt_especie.grid(row=0, column=3, padx=5, pady=5)

        tk.Label(form, text="Raza:").grid(row=1, column=0, padx=5, pady=5, sticky="e")
        self.txt_raza = tk.Entry(form, width=30)
        self.txt_raza.grid(row=1, column=1, padx=5, pady=5)

        tk.Label(form, text="Nacimiento (AAAA-MM-DD):").grid(row=1, column=2, padx=5, pady=5, sticky="e")
        self.txt_fecha = tk.Entry(form, width=30)
        self.txt_fecha.grid(row=1, column=3, padx=5, pady=5)

        tk.Label(form, text="Dueno:").grid(row=2, column=0, padx=5, pady=5, sticky="e")
        self.cb_dueno = ttk.Combobox(form, width=27, state="readonly")
        self.cb_dueno.grid(row=2, column=1, padx=5, pady=5)

        botones = tk.Frame(self.ventana)
        botones.pack(pady=10)

        for col, (texto, comando) in enumerate((
            ("Agregar", self._agregar),
            ("Modificar", self._modificar),
            ("Eliminar", self._eliminar),
            ("Limpiar", self._limpiar),
        )):
            tk.Button(botones, text=texto, width=15, command=comando).grid(row=0, column=col, padx=5)

        marco = tk.Frame(self.ventana)
        marco.pack(fill="both", expand=True, padx=10, pady=10)

        self.tabla = ttk.Treeview(
            marco,
            columns=("id", "nombre", "especie", "raza", "nacimiento", "dueno"),
            show="headings"
        )

        encabezados = (
            ("id", "ID", 50, "center"),
            ("nombre", "Nombre", 150, "w"),
            ("especie", "Especie", 110, "w"),
            ("raza", "Raza", 130, "w"),
            ("nacimiento", "Nacimiento", 110, "center"),
            ("dueno", "Dueno", 200, "w"),
        )

        for clave, texto, ancho, ancla in encabezados:
            self.tabla.heading(clave, text=texto)
            self.tabla.column(clave, width=ancho, anchor=ancla)

        scroll = ttk.Scrollbar(marco, orient="vertical", command=self.tabla.yview)
        self.tabla.configure(yscroll=scroll.set)

        self.tabla.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

        self.tabla.bind("<<TreeviewSelect>>", self._seleccionar)

    def _cargar_duenos(self):
        try:
            duenos = self.modelo.listar_duenos_combo()
            # Se incluye el id para que dos duenos con el mismo nombre no se mezclen.
            self.mapa_duenos = {f"{nombre} (#{id_d})": id_d for id_d, nombre in duenos}
            self.cb_dueno["values"] = list(self.mapa_duenos.keys())
        except Exception as e:
            messagebox.showerror("Error", f"No se pudieron cargar los duenos:\n{e}", parent=self.ventana)

    def _cargar_tabla(self):
        self.tabla.delete(*self.tabla.get_children())

        try:
            for fila in self.modelo.listar():
                # fila: id, nombre, especie, raza, fecha, dueno, id_dueno
                self.tabla.insert("", "end", values=fila[:6], tags=(str(fila[6]),))
        except Exception as e:
            messagebox.showerror("Error", f"Error al consultar mascotas:\n{e}", parent=self.ventana)

    def _limpiar(self):
        self.id_seleccionado = None

        for entrada in (self.txt_nombre, self.txt_especie, self.txt_raza, self.txt_fecha):
            entrada.delete(0, tk.END)

        self.cb_dueno.set("")
        self.tabla.selection_remove(self.tabla.selection())

    def _seleccionar(self, event):
        seleccion = self.tabla.selection()

        if not seleccion:
            return

        item = seleccion[0]
        valores = self.tabla.item(item, "values")
        id_dueno = self.tabla.item(item, "tags")[0]

        self.id_seleccionado = valores[0]

        for entrada, valor in (
            (self.txt_nombre, valores[1]),
            (self.txt_especie, valores[2]),
            (self.txt_raza, valores[3]),
            (self.txt_fecha, valores[4]),
        ):
            entrada.delete(0, tk.END)
            entrada.insert(0, valor)

        for clave, id_d in self.mapa_duenos.items():
            if str(id_d) == id_dueno:
                self.cb_dueno.set(clave)
                break

    def _validar(self):
        nombre = self.txt_nombre.get().strip()
        especie = self.txt_especie.get().strip()
        raza = self.txt_raza.get().strip()
        fecha = self.txt_fecha.get().strip()
        dueno_txt = self.cb_dueno.get().strip()

        if not all((nombre, especie, raza, fecha, dueno_txt)):
            messagebox.showwarning("Aviso", "Todos los campos son obligatorios.", parent=self.ventana)
            return None

        try:
            nacimiento = datetime.strptime(fecha, "%Y-%m-%d").date()
        except ValueError:
            messagebox.showwarning(
                "Aviso",
                "La fecha debe tener el formato AAAA-MM-DD (ej. 2022-05-30).",
                parent=self.ventana
            )
            return None

        if nacimiento > datetime.now().date():
            messagebox.showwarning("Aviso", "La fecha de nacimiento no puede ser futura.", parent=self.ventana)
            return None

        return nombre, especie, raza, fecha, self.mapa_duenos[dueno_txt]

    def _agregar(self):
        datos = self._validar()

        if datos is None:
            return

        try:
            self.modelo.agregar(*datos)
            messagebox.showinfo("Registro", "Mascota agregada correctamente.", parent=self.ventana)
            self._cargar_tabla()
            self._limpiar()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)

    def _modificar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona una mascota.", parent=self.ventana)
            return

        datos = self._validar()

        if datos is None:
            return

        try:
            if self.modelo.modificar(self.id_seleccionado, *datos):
                messagebox.showinfo("Actualizacion", "Mascota modificada correctamente.", parent=self.ventana)
            else:
                messagebox.showinfo("Actualizacion", "No se realizaron cambios.", parent=self.ventana)

            self._cargar_tabla()
            self._limpiar()
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)

    def _eliminar(self):
        if self.id_seleccionado is None:
            messagebox.showwarning("Aviso", "Selecciona una mascota.", parent=self.ventana)
            return

        if not messagebox.askyesno("Confirmar", "¿Deseas eliminar esta mascota?", parent=self.ventana):
            return

        try:
            ok, mensaje = self.modelo.eliminar(self.id_seleccionado)

            if ok:
                messagebox.showinfo("Eliminacion", mensaje, parent=self.ventana)
                self._cargar_tabla()
                self._limpiar()
            else:
                messagebox.showwarning("Aviso", mensaje, parent=self.ventana)
        except Exception as e:
            messagebox.showerror("Error", str(e), parent=self.ventana)
