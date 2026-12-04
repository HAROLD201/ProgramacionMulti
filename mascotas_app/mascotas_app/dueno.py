from mysql.connector import Error, IntegrityError


class Dueno:
    def __init__(self, db):
        self.db = db 

    def listar(self):
        return self.db.consultar(
            "SELECT id, nombre, telefono, direccion FROM duenos ORDER BY nombre"
        )

    def agregar(self, nombre, telefono, direccion):
        return self.db.ejecutar(
            "INSERT INTO duenos (nombre, telefono, direccion) VALUES (%s, %s, %s)",
            (nombre, telefono, direccion),
        )

    def modificar(self, id_dueno, nombre, telefono, direccion):
        return self.db.ejecutar(
            "UPDATE duenos SET nombre=%s, telefono=%s, direccion=%s WHERE id=%s",
            (nombre, telefono, direccion, id_dueno),
        )

    def eliminar(self, id_dueno):
        """Devuelve (ok, mensaje). Avisa si el dueno tiene mascotas."""
        try:
            self.db.ejecutar("DELETE FROM duenos WHERE id=%s", (id_dueno,))
            return True, "Dueno eliminado."
        except IntegrityError:
            return False, "No se puede eliminar: el dueno tiene mascotas registradas."
        except Error as e:
            return False, f"Error de base de datos: {e}"
