CREATE DATABASE IF NOT EXISTS gamecatalog CHARACTER SET utf8mb4;
USE gamecatalog;

CREATE TABLE IF NOT EXISTS desenvolvedoras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(100) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS categorias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(80) NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS jogos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    titulo VARCHAR(150) NOT NULL,
    preco DECIMAL(10,2) NOT NULL CHECK (preco >= 0),
    id_desenvolvedora INT NOT NULL,
    id_categoria INT NOT NULL,
    FOREIGN KEY (id_desenvolvedora) REFERENCES desenvolvedoras(id),
    FOREIGN KEY (id_categoria) REFERENCES categorias(id)
);
