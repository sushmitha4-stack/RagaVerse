import os

import psycopg
from flask import Flask, render_template, request, redirect


app = Flask(__name__)


# --------------------------------
# DATABASE CONNECTION
# --------------------------------

def get_db_connection():
    return psycopg.connect(
        host=os.getenv("RAGAVERSE_DB_HOST", "localhost"),
        dbname=os.getenv("RAGAVERSE_DB_NAME", "ragaverse_db"),
        user=os.getenv("RAGAVERSE_DB_USER", "postgres"),
        password=os.getenv("RAGAVERSE_DB_PASSWORD"),
        port=os.getenv("RAGAVERSE_DB_PORT", "5432")
    )


# --------------------------------
# HOME / ADMIN DASHBOARD
# --------------------------------

@app.route("/")
def home():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("SELECT COUNT(*) FROM raga")
                raga_count = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM tradition")
                tradition_count = cur.fetchone()[0]

                cur.execute("""
                    SELECT r.raga_id, r.raga_name, t.tradition_name
                    FROM raga r
                    JOIN tradition t
                    ON r.tradition_id = t.tradition_id
                    ORDER BY r.raga_id DESC
                    LIMIT 5
                """)
                recent_ragas = cur.fetchall()

                cur.execute("SELECT COUNT(*) FROM swara")
                swara_count = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM tala")
                tala_count = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM artist")
                artist_count = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM composition")
                composition_count = cur.fetchone()[0]

                cur.execute("SELECT COUNT(*) FROM recording")
                recording_count = cur.fetchone()[0]
                cur.execute("""
                    SELECT
                        r.raga_name,
                        t.tradition_name,
                        COUNT(c.composition_id) AS composition_count
                    FROM raga r
                    JOIN tradition t
                        ON r.tradition_id = t.tradition_id
                    LEFT JOIN composition c
                        ON r.raga_id = c.raga_id
                    GROUP BY r.raga_id, r.raga_name, t.tradition_name
                    ORDER BY composition_count DESC, r.raga_name
                """)
                raga_insights = cur.fetchall()

        return render_template(
            "dashboard.html",
            raga_count=raga_count,
            tradition_count=tradition_count,
            recent_ragas=recent_ragas,
            swara_count=swara_count,
            tala_count=tala_count,
            artist_count=artist_count,
            composition_count=composition_count,
            recording_count=recording_count,
            raga_insights=raga_insights
        )

    except Exception as e:
        return f"Database connection error: {e}"


# --------------------------------
# RAGA LIBRARY
# --------------------------------

@app.route("/ragas")
def raga_library():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT r.raga_id,
                           r.raga_name,
                           t.tradition_name,
                           r.arohana,
                           r.avarohana
                    FROM raga r
                    JOIN tradition t
                    ON r.tradition_id = t.tradition_id
                    ORDER BY r.raga_name
                """)

                ragas = cur.fetchall()

        return render_template(
            "raga_library.html",
            ragas=ragas
        )

    except Exception as e:
        return f"Database connection error: {e}"


# --------------------------------
# ADD NEW RAGA
# --------------------------------

@app.route("/raga/add", methods=["GET", "POST"])
def add_raga():

    if request.method == "POST":

        raga_name = request.form["raga_name"]
        tradition_id = request.form["tradition_id"]
        description = request.form["description"]
        arohana = request.form["arohana"]
        avarohana = request.form["avarohana"]

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:

                    cur.execute("""
                        INSERT INTO raga
                        (raga_name, tradition_id, description,
                         arohana, avarohana)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (
                        raga_name,
                        tradition_id,
                        description,
                        arohana,
                        avarohana
                    ))

            return redirect("/ragas")

        except Exception as e:
            return f"Error adding raga: {e}"

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                cur.execute("""
                    SELECT tradition_id, tradition_name
                    FROM tradition
                """)

                traditions = cur.fetchall()

        return render_template(
            "raga_form.html",
            traditions=traditions
        )

    except Exception as e:
        return f"Database connection error: {e}"


# --------------------------------
# EDIT EXISTING RAGA
# --------------------------------

@app.route("/raga/edit/<int:raga_id>", methods=["GET", "POST"])
def edit_raga(raga_id):

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                if request.method == "POST":

                    raga_name = request.form["raga_name"]
                    tradition_id = request.form["tradition_id"]
                    description = request.form["description"]
                    arohana = request.form["arohana"]
                    avarohana = request.form["avarohana"]

                    cur.execute("""
                        UPDATE raga
                        SET raga_name = %s,
                            tradition_id = %s,
                            description = %s,
                            arohana = %s,
                            avarohana = %s
                        WHERE raga_id = %s
                    """, (
                        raga_name,
                        tradition_id,
                        description,
                        arohana,
                        avarohana,
                        raga_id
                    ))

                    if cur.rowcount == 0:
                        return "Raga not found", 404

                    return redirect("/ragas")

                cur.execute("""
                    SELECT raga_id,
                           raga_name,
                           tradition_id,
                           description,
                           arohana,
                           avarohana
                    FROM raga
                    WHERE raga_id = %s
                """, (raga_id,))

                raga = cur.fetchone()

                if raga is None:
                    return "Raga not found", 404

                cur.execute("""
                    SELECT tradition_id, tradition_name
                    FROM tradition
                """)

                traditions = cur.fetchall()

        return render_template(
            "raga_form.html",
            raga=raga,
            traditions=traditions
        )

    except Exception as e:
        return f"Error editing raga: {e}"
# --------------------------------
# TALA EXPLORER
# --------------------------------

@app.route("/talas")
def tala_explorer():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        ta.tala_id,
                        ta.tala_name,
                        ta.beat_count,
                        ta.description,
                        tr.tradition_name
                    FROM tala ta
                    JOIN tradition tr
                    ON ta.tradition_id = tr.tradition_id
                    ORDER BY ta.tala_id
                """)

                talas = cur.fetchall()

        return render_template(
            "tala_library.html",
            talas=talas
        )

    except Exception as e:
        return f"Database connection error: {e}" 
# --------------------------------
# SWARA COLLECTION
# --------------------------------

@app.route("/swaras")
def swara_collection():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        s.swara_id,
                        s.swara_name,
                        s.swara_symbol,
                        s.description,
                        t.tradition_name
                    FROM swara s
                    JOIN tradition t
                    ON s.tradition_id = t.tradition_id
                    ORDER BY s.swara_id
                """)

                swaras = cur.fetchall()

        return render_template(
            "swara_library.html",
            swaras=swaras
        )

    except Exception as e:
        return f"Database connection error: {e}"
# --------------------------------
# DELETE RAGA
# --------------------------------

@app.route("/raga/delete/<int:raga_id>", methods=["POST"])
def delete_raga(raga_id):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute(
                    "DELETE FROM raga WHERE raga_id = %s",
                    (raga_id,)
                )

                if cur.rowcount == 0:
                    return "Raga not found", 404

        return redirect("/ragas")

    except Exception as e:
        return f"Error deleting raga: {e}"
@app.route("/artists")
def artist_library():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        a.artist_id,
                        a.artist_name,
                        a.artist_type,
                        a.biography,
                        t.tradition_name
                    FROM artist a
                    JOIN tradition t
                    ON a.tradition_id = t.tradition_id
                    ORDER BY a.artist_id
                """)
                artists = cur.fetchall()

        return render_template("artist_library.html", artists=artists)

    except Exception as e:
        return f"Database connection error: {e}"
@app.route("/compositions")
def composition_library():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        c.composition_id,
                        c.composition_title,
                        r.raga_name,
                        t.tala_name,
                        a.artist_name,
                        c.language,
                        c.description
                    FROM composition c
                    JOIN raga r
                        ON c.raga_id = r.raga_id
                    JOIN tala t
                        ON c.tala_id = t.tala_id
                    LEFT JOIN composition_artist ca
                        ON c.composition_id = ca.composition_id
                        AND ca.artist_role = 'Composer'
                    LEFT JOIN artist a
                        ON ca.artist_id = a.artist_id
                    ORDER BY c.composition_id
                """)

                compositions = cur.fetchall()

        return render_template(
            "composition_library.html",
            compositions=compositions
        )

    except Exception as e:
        return f"Database connection error: {e}"

@app.route("/studio")
def raga_studio():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                # Fetch Raga details
                cur.execute("""
                    SELECT raga_id, raga_name, arohana, avarohana
                    FROM raga
                    ORDER BY raga_name
                """)
                ragas = cur.fetchall()

                # Fetch Tala details
                cur.execute("""
                    SELECT tala_id, tala_name, beat_count, description
                    FROM tala
                    ORDER BY tala_name
                """)
                talas = cur.fetchall()

                # Fetch compositions with their composers
                cur.execute("""
                    SELECT
                        c.composition_id,
                        c.composition_title,
                        c.raga_id,
                        c.tala_id,
                        a.artist_name,
                        c.language
                    FROM composition c
                    LEFT JOIN composition_artist ca
                        ON c.composition_id = ca.composition_id
                        AND ca.artist_role = 'Composer'
                    LEFT JOIN artist a
                        ON ca.artist_id = a.artist_id
                    ORDER BY c.composition_title
                """)
                compositions = cur.fetchall()

        return render_template(
            "raga_studio.html",
            ragas=ragas,
            talas=talas,
            compositions=compositions
        )

    except Exception as e:
        return f"Database connection error: {e}"
@app.route("/composition/add", methods=["GET", "POST"])
def add_composition():
    if request.method == "POST":
        title = request.form["composition_title"]
        raga_id = request.form["raga_id"]
        tala_id = request.form["tala_id"]
        language = request.form["language"]
        description = request.form["description"]

        try:
            with get_db_connection() as conn:
                with conn.cursor() as cur:
                    cur.execute("""
                        INSERT INTO composition
                        (composition_title, raga_id, tala_id, language, description)
                        VALUES (%s, %s, %s, %s, %s)
                    """, (title, raga_id, tala_id, language, description))

            return redirect("/compositions")

        except Exception as e:
            return f"Error adding composition: {e}"

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT raga_id, raga_name FROM raga ORDER BY raga_name")
                ragas = cur.fetchall()

                cur.execute("SELECT tala_id, tala_name FROM tala ORDER BY tala_name")
                talas = cur.fetchall()

        return render_template(
            "composition_form.html",
            composition=None,
            ragas=ragas,
            talas=talas
        )

    except Exception as e:
        return f"Error loading composition form: {e}"

@app.route("/composition/edit/<int:composition_id>", methods=["GET", "POST"])
def edit_composition(composition_id):

    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:

                if request.method == "POST":
                    title = request.form["composition_title"]
                    raga_id = request.form["raga_id"]
                    tala_id = request.form["tala_id"]
                    language = request.form["language"]
                    description = request.form["description"]

                    cur.execute("""
                        UPDATE composition
                        SET composition_title = %s,
                            raga_id = %s,
                            tala_id = %s,
                            language = %s,
                            description = %s
                        WHERE composition_id = %s
                    """, (
                        title, raga_id, tala_id,
                        language, description, composition_id
                    ))

                    return redirect("/compositions")

                cur.execute("""
                    SELECT composition_id, composition_title,
                           raga_id, tala_id, language, description
                    FROM composition
                    WHERE composition_id = %s
                """, (composition_id,))

                composition = cur.fetchone()

                if composition is None:
                    return "Composition not found", 404

                cur.execute("""
                    SELECT raga_id, raga_name
                    FROM raga ORDER BY raga_name
                """)
                ragas = cur.fetchall()

                cur.execute("""
                    SELECT tala_id, tala_name
                    FROM tala ORDER BY tala_name
                """)
                talas = cur.fetchall()

        return render_template(
            "composition_form.html",
            composition=composition,
            ragas=ragas,
            talas=talas
        )

    except Exception as e:
        return f"Error editing composition: {e}"
@app.route("/composition/delete/<int:composition_id>", methods=["POST"])
def delete_composition(composition_id):
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    DELETE FROM composition
                    WHERE composition_id = %s
                """, (composition_id,))

        return redirect("/compositions")

    except Exception as e:
        return f"Error deleting composition: {e}"
@app.route("/raga-similarity")
def raga_similarity():
    try:
        with get_db_connection() as conn:
            with conn.cursor() as cur:
                cur.execute("""
                    SELECT
                        r.raga_id,
                        r.raga_name,
                        COALESCE(
                            array_agg(DISTINCT s.swara_symbol)
                            FILTER (WHERE s.swara_id IS NOT NULL),
                            ARRAY[]::varchar[]
                        ) AS swaras
                    FROM raga r
                    LEFT JOIN raga_swara rs
                        ON r.raga_id = rs.raga_id
                    LEFT JOIN swara s
                        ON rs.swara_id = s.swara_id
                    GROUP BY r.raga_id, r.raga_name
                    ORDER BY r.raga_name
                """)

                ragas = cur.fetchall()

        return render_template(
            "raga_similarity.html",
            ragas=ragas
        )

    except Exception as e:
        return f"Error loading Raga Similarity Explorer: {e}"

# --------------------------------
# RUN APPLICATION
# --------------------------------
if __name__ == "__main__":
    app.run(debug=True)
