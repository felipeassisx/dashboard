import pandas as pd
import matplotlib.pyplot as plt
import sqlite3
import flask
from flask import render_template, request, redirect
import os

app = flask.Flask(__name__)

def conectar_db():
    conexao = sqlite3.connect("banco.db")
    return conexao

def criar_tabela():
    conexao = conectar_db()
    cursor = conexao.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS gastos_mensais(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        categoria TEXT NOT NULL,
        descricao TEXT NOT NULL,
        valor REAL NOT NULL,
        data DATE NOT NULL
    )
    """)

    conexao.commit()
    conexao.close()

@app.route("/")
def homepage():

    conexao = conectar_db()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM gastos_mensais")

    gastos = cursor.fetchall()
    
     # Total gasto
    cursor.execute("SELECT SUM(valor) FROM gastos_mensais")
    total_gasto = cursor.fetchone()[0]

    # Quantidade de despesas
    cursor.execute("SELECT COUNT(*) FROM gastos_mensais")
    quantidade_despesas = cursor.fetchone()[0]

    # Média dos gastos
    cursor.execute("SELECT AVG(valor) FROM gastos_mensais")
    media_gastos = cursor.fetchone()[0]
    
    #dados do grafico
    cursor.execute("""
    SELECT categoria, sum(valor)
           FROM gastos_mensais
           GROUP BY categoria
    """)
    gastos_categoria = cursor.fetchall()
    labels = [item[0] for item in gastos_categoria]
    valores = [item[1] for item in gastos_categoria]
    conexao.close()
    return render_template(
        "index.html",
        gastos=gastos,
        total_gasto= total_gasto,
        quantidade_despesas= quantidade_despesas,
        media_gastos= media_gastos,
        gastos_categoria = gastos_categoria,
        labels=labels,
        valores=valores
    )

@app.route("/adicionar", methods=["POST"])
def adicionar_gasto():

    categoria = request.form["categoria"]
    descricao = request.form["descricao"]
    valor = request.form["valor"]
    data = request.form["data"]

    conexao = conectar_db()
    cursor = conexao.cursor()

    cursor.execute("""
    INSERT INTO gastos_mensais
    (categoria, descricao, valor, data)
    VALUES (?, ?, ?, ?)
    """, (
        categoria,
        descricao,
        valor,
        data
    ))
    

    conexao.commit()
    conexao.close()

    return redirect("/")

@app.route("/gastos")
def gastos():

    conexao = conectar_db()
    cursor = conexao.cursor()

    cursor.execute("SELECT * FROM gastos_mensais")

    dados = cursor.fetchall()

    conexao.close()

    return str(dados)


if __name__ == "__main__":
    criar_tabela()
    app.run(debug=True)