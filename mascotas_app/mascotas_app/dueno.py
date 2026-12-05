from mysql.connector import IntegrityError

class Dueno:
    def __init__(self, db):
        self.db = db

    def listar(self):
        return self.db.consultar(
            "SELECT id, nombre, telefono, direccion FROM duenos ORDER BY id"
        )

    def agregar(self, nombre, telefono, direccion):
        return self.db.ejecutar(
            "INSERT INTO duenos (nombre, telefono, direccion) VALUES (%s, %s, %s)",
            (nombre, telefono, direccion)
        )

    def modificar(self, id_dueno, nombre, telefono, direccion):
        return self.db.ejecutar(
            "UPDATE duenos SET nombre=%s, telefono=%s, direccion=%s WHERE id=%s",
            (nombre, telefono, direccion, id_dueno)
        )

    def eliminar(self, id_dueno):
        try:
            resultado = self.db.ejecutar(
                "DELETE FROM duenos WHERE id=%s",
                (id_dueno,)
            )

            if resultado:
                return True, "Dueno eliminado correctamente."

            return False, "El dueno no existe."

        except IntegrityError:
            return False, "No se puede eliminar porque tiene mascotas registradas."