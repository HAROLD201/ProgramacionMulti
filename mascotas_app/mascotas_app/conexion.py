
import configparser
from pathlib import Path

import mysql.connector
from mysql.connector import Error

RUTA_CONFIG = Path(__file__).resolve().parent / "config.example.ini"


class Conexion:
    def __init__(self, ruta=RUTA_CONFIG):
        cfg = configparser.ConfigParser()

        if not cfg.read(ruta):
            raise FileNotFoundError(
                "No se encontro el archivo config.example.ini."
            )

        self.params = dict(cfg["mysql"])
        self.params["port"] = int(self.params.get("port", 3306))
        self.cnx = None

    def conectar(self):
        if self.cnx is None or not self.cnx.is_connected():
            self.cnx = mysql.connector.connect(**self.params)

        return self.cnx

    def consultar(self, sql, params=None):
        cur = self.conectar().cursor()

        try:
            cur.execute(sql, params or ())
            return cur.fetchall()

        finally:
            cur.close()

    def ejecutar(self, sql, params=None):
        cur = self.conectar().cursor()

        try:
            cur.execute(sql, params or ())
            self.cnx.commit()
            return cur.rowcount

        except Error:
            self.cnx.rollback()
            raise

        finally:
            cur.close()

    def cerrar(self):
        if self.cnx is not None and self.cnx.is_connected():
            self.cnx.close()
            self.cnx = None


if __name__ == "__main__":
    db = None

    try:
        db = Conexion()

        for fila in db.consultar(
            "SELECT id, nombre, telefono FROM duenos"
        ):
            print(fila)

        print("Conexion Ready")

    except Exception as e:
        print("Error:", e)

    finally:
        if db is not None:
            db.cerrar()
