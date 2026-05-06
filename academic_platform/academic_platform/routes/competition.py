from flask import Blueprint, render_template, request, redirect, session, flash
from database import conn
from datetime import datetime

competition_bp = Blueprint("competition", __name__)

# ===============================
# DASHBOARD
# ===============================
@competition_bp.route("/dashboard")
def dashboard():

    if not session.get("user"):
        return redirect("/login")

    cursor = conn.cursor()
    user_id = session.get("user")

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
        COUNT(p.id) as total_join,

    CASE 
        WHEN GETDATE() < c.register_start THEN 'not_started'
        WHEN GETDATE() > c.deadline THEN 'ended'
        ELSE 'open'
    END as status

    FROM competitions c
    LEFT JOIN competition_participants p
    ON c.id = p.competition_id

    GROUP BY
        c.id,
        c.title,
        c.description,
        c.organization,
        c.prize,
        c.register_start,
        c.register_end,
        c.deadline
    ORDER BY 
    CASE 
        WHEN GETDATE() BETWEEN c.register_start AND c.deadline THEN 1
        WHEN GETDATE() < c.register_start THEN 2
        ELSE 3
    END,
    c.deadline ASC
    """)

    competitions = cursor.fetchall()

    # danh sách đã tham gia
    cursor.execute("""
    SELECT competition_id FROM competition_participants
    WHERE user_id = ?
    """, (user_id,))

    joined_competitions = [row[0] for row in cursor.fetchall()]

    cursor.close()

    return render_template(
        "dashboard.html",
        competitions=competitions,
        joined_competitions=joined_competitions
    )


# ===============================
# THAM GIA CUỘC THI
# ===============================
@competition_bp.route("/join/<int:id>")
def join_competition(id):

    if not session.get("user"):
        return redirect("/login")

    user_id = session.get("user")
    cursor = conn.cursor()

    cursor.execute("""
    SELECT register_start, register_end
    FROM competitions
    WHERE id = ?
    """, (id,))

    comp = cursor.fetchone()

    if not comp:
        flash("❌ Không tìm thấy cuộc thi")
        return redirect("/dashboard")

    now = datetime.now()
    start = comp[0]
    end = comp[1]

    if not isinstance(start, datetime):
        start = datetime.combine(start, datetime.min.time())

    if not isinstance(end, datetime):
        end = datetime.combine(end, datetime.max.time())

    if now < start:
        flash("⏳ Chưa tới thời gian đăng ký!")
        return redirect("/dashboard")

    if now > end:
        flash("⛔ Cuộc thi đã hết hạn!")
        return redirect("/dashboard")

    # check đã tham gia
    cursor.execute("""
    SELECT * FROM competition_participants
    WHERE competition_id = ? AND user_id = ?
    """, (id, user_id))

    if cursor.fetchone():
        flash("⚠️ Bạn đã đăng ký rồi!")
        return redirect("/dashboard")

    # insert
    cursor.execute("""
    INSERT INTO competition_participants (competition_id, user_id)
    VALUES (?,?)
    """, (id, user_id))

    conn.commit()
    cursor.close()

    flash("🎉 Tham gia thành công!")
    return redirect("/dashboard")


# ===============================
# CHI TIẾT CUỘC THI
# ===============================
@competition_bp.route("/competition/<int:id>")
def competition_detail(id):

    cursor = conn.cursor()

    cursor.execute("""
    SELECT * FROM competitions
    WHERE id = ?
    """, (id,))

    competition = cursor.fetchone()
    cursor.close()

    now = datetime.now()

    start = competition.register_start
    deadline = competition.deadline

    if not isinstance(start, datetime):
        start = datetime.combine(start, datetime.min.time())

    if not isinstance(deadline, datetime):
        deadline = datetime.combine(deadline, datetime.max.time())

    if now < start:
        status = "not_started"
    elif now > deadline:
        status = "ended"
    else:
        status = "open"

    return render_template(
        "competition_detail.html",
        competition=competition,
        status=status
    )


# ===============================
# CUỘC THI ĐÃ THAM GIA
# ===============================
@competition_bp.route("/my_competitions")
def my_competitions():

    if not session.get("user"):
        return redirect("/login")

    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        c.id, 
        c.title,
        c.organization,
        c.deadline
    FROM competitions c
    JOIN competition_participants p
    ON c.id = p.competition_id
    WHERE p.user_id = ?
    """, (session.get("user"),))

    competitions = cursor.fetchall()

    cursor.close()

    return render_template(
        "my_competitions.html",
        competitions=competitions
    )


# ===============================
# ĐĂNG CUỘC THI MỚI
# ===============================
@competition_bp.route("/add_competition", methods=["GET", "POST"])
def add_competition():

    if not session.get("user"):
        return redirect("/login")

    if request.method == "POST":
        title = request.form.get("title")
        description = request.form.get("description")
        organization = request.form.get("organization")
        prize = request.form.get("prize")
        register_start = request.form.get("register_start")
        register_end = request.form.get("register_end")
        deadline = request.form.get("deadline")

        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO competitions 
        (title, description, organization, prize, register_start, register_end, deadline)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (title, description, organization, prize, register_start, register_end, deadline))

        conn.commit()
        cursor.close()

        flash("🎉 Tạo cuộc thi thành công!")
        return redirect("/dashboard")

    return render_template("add_competition.html")


# ===============================
# DATA CHO BIỂU ĐỒ
# ===============================
@competition_bp.route("/dashboard_data")
def dashboard_data():

    cursor = conn.cursor()

    cursor.execute("""
    SELECT c.title, COUNT(p.id)
    FROM competitions c
    LEFT JOIN competition_participants p
    ON c.id = p.competition_id
    GROUP BY c.title
    """)

    data = cursor.fetchall()

    labels = []
    values = []

    for row in data:
        labels.append(row[0])
        values.append(row[1])

    cursor.close()

    return {
        "labels": labels,
        "values": values
    }


# ===============================
# TRANG BIỂU ĐỒ
# ===============================
@competition_bp.route("/dashboard_chart")
def dashboard_chart():
    return render_template("dashboard_chart.html")