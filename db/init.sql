CREATE DATABASE IF NOT EXISTS monitoramento;
USE monitoramento;

CREATE TABLE IF NOT EXISTS leituras (
    id INT AUTO_INCREMENT PRIMARY KEY,
    entry_id INT,
    data_hora DATETIME,
    temperatura FLOAT,
    umidade FLOAT,
    origem_dado VARCHAR(50) DEFAULT 'ThingSpeak',
    data_insercao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
