from flask import Blueprint, render_template, session, redirect
from database import conn

admin_bp = Blueprint("admin", __name__)


@admin_bp.route("/admin-dashboard")
def admin_dashboard():

    print("SESSION:", session)

    # 🔥 CHECK LOGIN
    if not session.get("user"):
        return redirect("/login")

    # 🔥 CHECK ADMIN
    if session.get("role") != "admin":
        return redirect("/login")

    cursor = conn.cursor()

    # =====================
    # 📊 THỐNG KÊ TỔNG
    # =====================
    cursor.execute("SELECT COUNT(*) FROM Users")
    total_users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM competition_participants")
    total_join = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM submissions")
    total_submit = cursor.fetchone()[0]

    # =====================
    # 🔥 TOP THAM GIA
    # =====================
    cursor.execute("""
        SELECT TOP 5 c.title, COUNT(*) AS total
        FROM competition_participants p
        JOIN competitions c ON p.competition_id = c.id
        GROUP BY c.title
        ORDER BY total DESC
    """)
    top_join = cursor.fetchall()

    # =====================
    # 📝 TOP NỘP BÀI
    # =====================
    cursor.execute("""
        SELECT TOP 5 c.title, COUNT(*) AS total
        FROM submissions s
        JOIN competitions c ON s.competition_id = c.id
        GROUP BY c.title
        ORDER BY total DESC
    """)
    top_submit = cursor.fetchall()

    cursor.close()

    # =====================
    # 📈 DATA CHO CHART
    # =====================
    top_join_labels = [row[0] for row in top_join]
    top_join_values = [row[1] for row in top_join]

    top_submit_labels = [row[0] for row in top_submit]
    top_submit_values = [row[1] for row in top_submit]

    return render_template(
        "admin_dashboard.html",
        total_users=total_users,
        total_join=total_join,
        total_submit=total_submit,
        top_join_labels=top_join_labels,
        top_join_values=top_join_values,
        top_submit_labels=top_submit_labels,
        top_submit_values=top_submit_values
    )