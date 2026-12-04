
CREATE DATABASE IF NOT EXISTS mascotas
CHARACTER SET utf8mb4
COLLATE utf8mb4_unicode_ci;

USE mascotas;

CREATE TABLE IF NOT EXISTS duenos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    telefono VARCHAR(20) NOT NULL,
    direccion VARCHAR(150) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS mascotas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    especie VARCHAR(50) NOT NULL,
    raza VARCHAR(50) NOT NULL,
    fecha_nacimiento DATE NOT NULL,
    id_dueno INT NOT NULL,
    CONSTRAINT fk_mascotas_duenos
        FOREIGN KEY (id_dueno)
        REFERENCES duenos(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS vacunas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre_vacuna VARCHAR(100) NOT NULL,
    fecha DATE NOT NULL,
    proxima_dosis DATE NOT NULL,
    id_mascota INT NOT NULL,
    CONSTRAINT fk_vacunas_mascotas
        FOREIGN KEY (id_mascota)
        REFERENCES mascotas(id)
        ON DELETE RESTRICT
        ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

INSERT INTO duenos (nombre, telefono, direccion) VALUES
('Pepito Mejia', '9876-5432', 'Col. Las Brisas, Santa Ana'),
('Elena Nito', '9765-4321', 'Barrio El Centro, La Ceiba'),
('Lionel Messi', '3344-5566', 'Col. Kennedy, Tegucigalpa'),
('Maria Fernandez', '8899-0011', 'Res. Los Pinos, San Pedro Sula'),
('Harold Wong', '9123-4567', 'Barrio Guadalupe, Tela'),
('Jonathan Ronaldo', '3210-9876', 'Col. Miraflores, Comayagua');

INSERT INTO mascotas (nombre, especie, raza, fecha_nacimiento, id_dueno) VALUES
('Macha', 'Perro', 'Labrador', '2020-03-15', 1),
('Luna', 'Gato', 'Siames', '2021-07-02', 2),
('Floki', 'Perro', 'Aguacatero', '2019-11-20', 3),
('Mishi', 'Gato', 'Persa', '2022-01-10', 4),
('Coco', 'Perro', 'Poodle', '2023-05-25', 5),
('Nemo', 'Conejo', 'Enano', '2022-09-30', 6),
('Max', 'Perro', 'Aguacatero', '2021-12-05', 1);

INSERT INTO vacunas (nombre_vacuna, fecha, proxima_dosis, id_mascota) VALUES
('Rabia', '2025-03-10', '2026-03-10', 1),
('Parvovirus', '2025-04-15', '2026-04-15', 1),
('Triple felina', '2025-06-01', '2026-06-01', 2),
('Rabia', '2025-02-20', '2026-02-20', 3),
('Moquillo', '2025-05-12', '2026-05-12', 3),
('Rabia felina', '2025-08-08', '2026-08-08', 4),
('Rabia', '2025-09-01', '2026-09-01', 5),
('Mixomatosis', '2025-10-14', '2026-10-14', 6),
('Parvovirus', '2025-07-22', '2026-07-22', 7);

SELECT * FROM duenos;
SELECT * FROM mascotas;
SELECT * FROM vacunas;
