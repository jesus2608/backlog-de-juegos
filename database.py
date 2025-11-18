import sqlite3
import json

DB_NAME = 'juegos_backlog.db'


def init_db():
    """
    Crea la tabla 'juegos' y añade las nuevas columnas fijas
    si no existen.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS juegos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        platform TEXT,
        status TEXT,
        imageUrl TEXT
    )
    ''')

    # --- ¡CAMBIO! Añadimos las nuevas columnas fijas ---
    try:
        cursor.execute("ALTER TABLE juegos ADD COLUMN horas_jugadas TEXT")
    except sqlite3.OperationalError:
        pass  # La columna ya existe

    try:
        cursor.execute("ALTER TABLE juegos ADD COLUMN personajes_favoritos TEXT")
    except sqlite3.OperationalError:
        pass  # La columna ya existe
    # --------------------------------------------------

    # (Opcional) Borrar la columna vieja si ya no la quieres
    # try:
    #     cursor.execute("ALTER TABLE juegos DROP COLUMN custom_data")
    # except sqlite3.OperationalError:
    #     pass

    conn.commit()
    conn.close()


# --- CREATE (MODIFICADO) ---
def create_juego(title, platform, status, imageUrl, horas_jugadas, personajes_favoritos):
    """Inserta un nuevo juego en la base de datos."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO juegos (title, platform, status, imageUrl, horas_jugadas, personajes_favoritos) VALUES (?, ?, ?, ?, ?, ?)",
            (title, platform, status, imageUrl, horas_jugadas, personajes_favoritos)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error al crear juego: {e}")
        return False


# --- READ (MODIFICADO PARA FILTROS) ---
def read_juegos_filtrados(title, platform, status):
    """Busca juegos por título, plataforma y/o estado."""
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row # Esto ya devuelve diccionarios
        cursor = conn.cursor()

        query = "SELECT * FROM juegos WHERE 1=1"
        params = []

        if title:
            query += " AND title LIKE ?"
            params.append(f"%{title}%")
        if platform:
            query += " AND platform LIKE ?"
            params.append(f"%{platform}%")
        if status and status != 'Todos':
            query += " AND status = ?"
            params.append(status)
        query += " ORDER BY title"

        cursor.execute(query, params)
        # --- ¡CAMBIO! No más JSON, solo convertimos a dict ---
        juegos = [dict(row) for row in cursor.fetchall()]
        # ----------------------------------------------------
        conn.close()
        return juegos
    except sqlite3.Error as e:
        print(f"Error al filtrar juegos: {e}")
        return []


# --- READ (MODIFICADO PARA TODOS LOS JUEGOS) ---
def read_juegos():
    """Devuelve todos los juegos como una lista de diccionarios."""
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM juegos ORDER BY title")
        # --- ¡CAMBIO! No más JSON ---
        juegos = [dict(row) for row in cursor.fetchall()]
        # --------------------------
        conn.close()
        return juegos
    except sqlite3.Error as e:
        print(f"Error al leer juegos: {e}")
        return []


# --- READ (MODIFICADO PARA ID) ---
def read_juego_por_id(game_id):
    """Devuelve un solo juego por su ID."""
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM juegos WHERE id = ?", (game_id,))
        row = cursor.fetchone()

        if not row:
            conn.close()
            return None

        # --- ¡CAMBIO! No más JSON ---
        juego_dict = dict(row)
        # --------------------------
        conn.close()
        return juego_dict
    except sqlite3.Error as e:
        print(f"Error al leer juego por ID: {e}")
        return None


# --- UPDATE (MODIFICADO) ---
def update_juego(game_id, title, platform, status, imageUrl, horas_jugadas, personajes_favoritos):
    """Actualiza un juego existente por su ID."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE juegos SET title = ?, platform = ?, status = ?, imageUrl = ?, horas_jugadas = ?, personajes_favoritos = ? WHERE id = ?",
            (title, platform, status, imageUrl, horas_jugadas, personajes_favoritos, game_id)
        )
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error al actualizar juego: {e}")
        return False


# --- DELETE (Sin cambios) ---
def delete_juego(game_id):
    """Borra un juego por su ID."""
    try:
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM juegos WHERE id = ?", (game_id,))
        conn.commit()
        conn.close()
        return True
    except sqlite3.Error as e:
        print(f"Error al borrar juego: {e}")
        return False


# Inicializa la BD (añadirá las nuevas columnas si es necesario)
init_db()