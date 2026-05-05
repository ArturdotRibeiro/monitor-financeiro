const express = require('express');
const axios = require('axios');
const mysql = require('mysql2');
require('dotenv').config();

const app = express();
app.use(express.json());

// Conexão com retry
function conectarBanco(tentativas = 10) {
    const db = mysql.createConnection({
        host: process.env.DB_HOST || 'db',
        user: process.env.DB_USER || 'root',
        password: process.env.DB_PASS || 'rootpassword',
        database: process.env.DB_NAME || 'financeiro_db'
    });

    db.connect((err) => {
        if (err) {
            if (tentativas === 0) {
                console.error('Não foi possível conectar ao banco após várias tentativas.');
                process.exit(1);
            }
            console.log(`Banco não disponível, tentando novamente em 3s... (${tentativas} tentativas restantes)`);
            setTimeout(() => conectarBanco(tentativas - 1), 3000);
            return;
        }
        console.log('Conectado ao banco de dados!');
        iniciarServidor(db);
    });
}

function iniciarServidor(db) {
    app.get('/financeiro/coletar', async (req, res) => {
        const moeda = req.query.moeda || 'bitcoin';

        try {
            const url = `https://api.coingecko.com/api/v3/simple/price?ids=${moeda}&vs_currencies=usd`;
            const response = await axios.get(url);

            if (!response.data[moeda]) {
                return res.status(404).send('Moeda não encontrada. Tente "bitcoin" ou "ethereum".');
            }

            const preco = response.data[moeda].usd;

            const query = 'INSERT INTO precos (moeda, preco) VALUES (?, ?)';
            db.query(query, [moeda, preco], (err) => {
                if (err) return res.status(500).send('Erro ao salvar no banco.');
                res.send(`Preço do ${moeda}: USD ${preco} salvo com sucesso!`);
            });
        } catch (error) {
            res.status(500).send('Erro ao conectar com a API financeira.');
        }
    });

    app.listen(3000, () => console.log('API Financeira rodando na porta 3000'));
}

conectarBanco();