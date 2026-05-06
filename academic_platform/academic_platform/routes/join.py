from flask import Blueprint, session, redirect
from database import conn

join_bp = Blueprint("join", __name__)

@join_bp.route("/join/<int:competition_id>")
def join(competition_id):

    if not session.get("user"):
        return redirect("/login")

    user_id = session["user"]["id"]

    cursor = conn.cursor()

    # kiểm tra đã tham gia chưa
    cursor.execute("""
        SELECT * FROM participants 
        WHERE competition_id = ? AND user_id = ?
    """, (competition_id, user_id))

    exist = cursor.fetchone()

    # nếu chưa thì insert
    if not exist:
        cursor.execute("""
            INSERT INTO participants (competition_id, user_id)
            VALUES (?, ?)
        """, (competition_id, user_id))
        conn.commit()

    cursor.close()

    return redirect("/dashboard")