import sqlite3
from pathlib import Path
from film import Film   # Importerer Film-klassen, som bruges til at oprette film-objekter

DB_FILE = "Movies.db"   # Navnet på SQLite-databasen


class Database:

    def _connect(self):
        # Opretter forbindelse til databasen og returnerer en connection
        # row_factory gør, at vi kan tilgå kolonner ved navn (fx row["title"])
        conn = sqlite3.connect(DB_FILE)
        conn.row_factory = sqlite3.Row
        return conn

    def _execute(self, query, params=()):
        # Bruges til INSERT, UPDATE og DELETE — kommandoer uden returnværdi
        conn = self._connect()
        try:
            conn.execute(query, params)  # Eksekverer SQL-kommando
            conn.commit()                # Gemmer ændringerne i databasen
        finally:
            conn.close()                 # Sørger for at forbindelsen altid lukkes

    def _run_query(self, query, params=()):
        # Bruges til SELECT-forespørgsler — returnerer resultater
        conn = self._connect()
        try:
            cur = conn.execute(query, params)  # Eksekverer SELECT
            rows = cur.fetchall()              # Henter alle rækker som Row-objekter
        finally:
            conn.close()
        return rows  # Returnerer listen af rækker

    # -------------------------------------------------------------------
    # OOP-version: disse metoder returnerer Film-objekter fremfor rå data
    # -------------------------------------------------------------------

    def search(self, term):
        # Søger efter film hvor titlen indeholder søgetermen
        query = "SELECT * FROM movies WHERE title LIKE ?"
        rows = self._run_query(query, (f"%{term}%",))  # "%" bruges til wildcard-søgning
        # Konverterer hver række til et Film-objekt
        return [Film(r["id"], r["title"], r["genre"], r["director"], r["year"]) for r in rows]

    def load(self, movie_id):
        # Henter én film baseret på dens id
        query = "SELECT * FROM movies WHERE id = ?"
        rows = self._run_query(query, (movie_id,))
        if not rows:      # Hvis der ikke findes en film med det id
            return None
        r = rows[0]       # Der returneres kun én række, så vi tager den første
        return Film(r["id"], r["title"], r["genre"], r["director"], r["year"])

    def load_all(self):
        # Henter alle film i databasen
        query = "SELECT * FROM movies"
        rows = self._run_query(query)
        # Returnerer en liste af Film-objekter
        return [Film(r["id"], r["title"], r["genre"], r["director"], r["year"]) for r in rows]

    def insert(self, film: Film):
        # Indsætter en ny film i databasen
        query = "INSERT INTO movies (title, genre, director, year) VALUES (?, ?, ?, ?)"
        # Parametre hentes fra film-objektets attributter
        self._execute(query, (film.title, film.genre, film.director, film.year))

    def update(self, film_id, film: Film):
        # Opdaterer en eksisterende film baseret på id
        query = """
            UPDATE movies 
            SET title = ?, genre = ?, director = ?, year = ?
            WHERE id = ?
        """
        self._execute(query, (film.title, film.genre, film.director, film.year, film_id))

    def delete(self, movie_id):
        # Sletter en film fra databasen baseret på id
        query = "DELETE FROM movies WHERE id = ?"
        self._execute(query, (movie_id,))
