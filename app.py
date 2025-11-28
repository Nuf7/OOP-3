from flask import Flask, request, render_template, g, redirect, url_for
import sqlite3
from pathlib import Path
from database import Database

# Denne sektion importerer de nødvendige moduler til programmet.
# Flask bruges til at oprette en webapplikation, hvor man kan håndtere ruter, 
# modtage brugerinput og vise HTML-sider via templates.
# 'sqlite3' bruges til at forbinde applikationen til en SQLite-database, 
# mens 'g' gør det muligt at gemme variabler (som f.eks. databaseforbindelser) 
# midlertidigt for hver web-request, så man ikke skal åbne forbindelsen igen og igen.


COLUMNS = ["title", "genre", "director", "year"]  # Kolonner, der hentes fra databasen
app = Flask(__name__)  # Opretter Flask-applikationen
DB_Name = "Movies.db"  # Navnet på SQLite-databasen
DB_Film = Path(DB_Name).resolve()

# Denne funktion håndterer forbindelsen til databasen.
# Når en side (route) bliver indlæst, tjekker funktionen om der allerede findes 
# en databaseforbindelse i 'g'. Hvis ikke, oprettes en ny forbindelse til databasen 
# 'Movies.db'. row_factory sættes til sqlite3.Row, så rækker kan tilgås som ordbøger, 
# hvilket gør det lettere at arbejde med dataene i Python og HTML-templates.

def get_db_films():
    if "db" not in g:
        g.db = sqlite3.connect(DB_Film)
        g.db.row_factory = sqlite3.Row
    return g.db


# Denne funktion sørger for, at databasen bliver lukket korrekt,
# når en request er færdigbehandlet (altså når Flask har sendt svar til brugeren).
# Dette sker automatisk ved hjælp af Flask’s "teardown_appcontext"-decorator.
# Det sikrer, at der ikke opstår hukommelseslæk eller åbne forbindelser i systemet.

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()


# Denne route (/movies) viser en liste over film.
# Den henter eventuelt et søgeord fra URL’en og bruger det til at søge i databasen.
# Hvis brugeren har indtastet noget i søgefeltet, bliver der bygget en SQL-forespørgsel,
# som søger i alle kolonner (titel, genre, instruktør og år) uanset store/små bogstaver.
# Resultaterne konverteres derefter til dictionaries, som sendes til HTML-siden 'films.html'.
# Hvis der ikke er nogen søgning, vises en tom liste.

@app.route("/movies")
def movies_page():
    search_query = request.args.get("search", "").strip().lower()
    db = get_db_films()
    with db:
        if search_query:
            where_clause = " OR ".join([f"LOWER({col}) LIKE ?" for col in COLUMNS])
            params = [f"%{search_query}%" for _ in COLUMNS]
            cur = db.execute(
                f"SELECT {', '.join(COLUMNS)} FROM movies WHERE {where_clause}",
                params
            )
            data = cur.fetchall()
        else:
            data = []

    movies = [dict(u) for u in data]
    return render_template("films.html", title="Filmoversigt", movies=movies, search=search_query)


# Denne route (/add) håndterer indsendelse af en ny film via en HTML-formular.
# Når brugeren sender formularen, modtager funktionen filmens titel, genre, 
# instruktør og årstal fra requesten og indsætter dem i databasen som en ny række.
# Efter indsættelsen gemmes ændringerne med 'commit()', og brugeren sendes 
# tilbage til filmoversigten (/movies), så den opdaterede liste kan vises.

@app.route("/add", methods=["POST"])
def add_movie():    
    db = get_db_films()
    title = request.form["title"]
    genre = request.form["genre"]
    director = request.form["director"]
    year = request.form["year"]

    db.execute(
        "INSERT INTO movies (title, genre, director, year) VALUES (?, ?, ?, ?)",
        (title, genre, director, year),
    )
    db.commit()
    return redirect(url_for("movies_page"))


# Denne route (/) viser forsiden af applikationen.
# Den bruger HTML-filen 'index.html' som template og sender en titel til siden.

@app.route("/")      
def index():            
    return render_template("index.html", title="Forside")

# Denne route (/docs) viser dokumentationssiden, hvor brugeren kan læse om systemet.
# Ligesom de andre sider bruger den en HTML-template ('docs.html').

@app.route("/docs")
def docs():
    return render_template("docs.html", title="Dokumentation")


# Denne del sikrer, at Flask-serveren kun starter, hvis scriptet køres direkte
# (og ikke importeres som modul i et andet program).
# 'debug=True' betyder, at serveren automatisk genstarter ved ændringer i koden 
# og viser detaljerede fejlmeddelelser – nyttigt under udvikling.

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
