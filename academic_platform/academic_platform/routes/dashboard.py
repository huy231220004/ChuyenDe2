from flask import Blueprint, render_template, request, session, redirect
from database import conn

dashboard_bp = Blueprint("dashboard", __name__)

@dashboard_bp.route("/dashboard")
def dashboard():

    # chưa login
    if not session.get("user"):
        return redirect("/login")

    # 🔥 CHẶN ADMIN (QUAN TRỌNG NHẤT)
    if session.get("role") == "admin":
        return redirect("/admin-dashboard")

    cursor = conn.cursor()

    user_id = session["user"]   

    # =====================
    # THỐNG KÊ
    # =====================
    cursor.execute("SELECT COUNT(*) FROM users")
    users = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM competitions")
    total_competitions = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM submissions")
    submissions = cursor.fetchone()[0]

    # =====================
    # SEARCH
    # =====================
    q = request.args.get("q", "").strip()

    if q:
        keywords = q.lower().split()

        conditions = []
        params = []

        for word in keywords:
            conditions.append("LOWER(TRIM(c.title)) LIKE ?")
            params.append(f"%{word}%")

        where_clause = " AND ".join(conditions)

        sql = f"""
        SELECT 
            c.id,
            c.title,
            c.description,
            c.organization,
            c.prize,
            c.register_start,
            c.register_end,
            c.deadline,

            (SELECT COUNT(*) 
             FROM participants p 
             WHERE p.competition_id = c.id) as total_join,

            CASE 
                WHEN EXISTS (
                    SELECT 1 FROM participants p 
                    WHERE p.competition_id = c.id 
                    AND p.user_id = ?
                )
                THEN 1 ELSE 0
            END as joined

        FROM competitions c
        WHERE {where_clause}
        """

        cursor.execute(sql, (user_id, *params))

    else:
        cursor.execute("""
        SELECT 
            c.id,
            c.title,
            c.description,
            c.organization,
            c.prize,
            c.register_start,
            c.register_end,
            c.deadline,

            (SELECT COUNT(*) 
             FROM participants p 
             WHERE p.competition_id = c.id) as total_join,

            CASE 
                WHEN EXISTS (
                    SELECT 1 FROM participants p 
                    WHERE p.competition_id = c.id 
                    AND p.user_id = ?
                )
                THEN 1 ELSE 0
            END as joined

        FROM competitions c
        """, (user_id,))

    columns = [col[0] for col in cursor.description]
    competitions = [dict(zip(columns, row)) for row in cursor.fetchall()]

    for c in competitions:
        c["joined"] = int(c["joined"])

    cursor.close()

    return render_template(
        "dashboard.html",
        users=users,
        total_competitions=total_competitions,
        submissions=submissions,
        competitions=competitions,
        q=q
    )