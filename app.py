import os
import psycopg2
from flask import Flask, render_template, request, redirect
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg2.connect(DATABASE_URL)


def init_db():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS tareas (
            id SERIAL PRIMARY KEY,
            titulo VARCHAR(100) NOT NULL,
            descripcion TEXT,
            estado VARCHAR(20) DEFAULT 'Pendiente'
        );
    """)
    conn.commit()
    cur.close()
    conn.close()


@app.route("/")
def index():
    init_db()
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, titulo, descripcion, estado FROM tareas ORDER BY id DESC;")
    tareas = cur.fetchall()
    cur.close()
    conn.close()
    return render_template("index.html", tareas=tareas)


@app.route("/agregar", methods=["POST"])
def agregar():
    titulo = request.form["titulo"]
    descripcion = request.form["descripcion"]

    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO tareas (titulo, descripcion, estado) VALUES (%s, %s, %s);",
        (titulo, descripcion, "Pendiente")
    )
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")


@app.route("/completar/<int:id>")
def completar(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE tareas SET estado = 'Completada' WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")


@app.route("/eliminar/<int:id>")
def eliminar(id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM tareas WHERE id = %s;", (id,))
    conn.commit()
    cur.close()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
