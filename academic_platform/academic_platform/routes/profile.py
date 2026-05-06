from flask import Blueprint, render_template
from database import cursor

profile_bp = Blueprint("profile", __name__)

@profile_bp.route("/profile/<int:user_id>")
def profile(user_id):

    cursor.execute(
        "SELECT username, email FROM users WHERE id=?",
        user_id
    )
    user = cursor.fetchone()

    cursor.execute(
        "SELECT title FROM competitions"
    )
    competitions = cursor.fetchall()

    return render_template(
        "profile.html",
        user=user,
        competitions=competitions
    )