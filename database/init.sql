CREATE DATABASE IF NOT EXISTS financeiro_db;
USE financeiro_db;

-- Tabela para armazenar os preços das moedas
CREATE TABLE IF NOT EXISTS precos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    moeda VARCHAR(50),
    preco DECIMAL(20, 8),
    data_coleta TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela para usuários (usaremos na parte de segurança)
CREATE TABLE IF NOT EXISTS usuarios (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL
);
