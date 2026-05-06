from flask import Blueprint, render_template, request, redirect, session
from database import conn

discussion_bp = Blueprint("discussion", __name__)

# =========================
# Trang thảo luận
# =========================
@discussion_bp.route("/discussion")
def discussion():

    cursor = conn.cursor()

    # 🔥 Lấy bài + tên + like
    cursor.execute("""
        SELECT d.id, d.content, d.created_at,
               u.fullname,
               COUNT(l.id) as like_count
        FROM Discussions d
        LEFT JOIN Users u ON d.user_id = u.id
        LEFT JOIN likes l ON d.id = l.discussion_id
        GROUP BY d.id, d.content, d.created_at, u.fullname
        ORDER BY d.created_at DESC
    """)
    discussions = cursor.fetchall()

    # 🔥 Lấy comments
    cursor.execute("""
        SELECT c.*, u.fullname
        FROM Comments c
        LEFT JOIN Users u ON c.user_id = u.id
        ORDER BY c.created_at ASC
    """)
    comments = cursor.fetchall()

    return render_template("discussion.html", discussions=discussions, comments=comments)


# =========================
# Đăng bài thảo luận
# =========================
@discussion_bp.route("/add_discussion", methods=["POST"])
def add_discussion():

    if "user" not in session:
        return redirect("/login")

    content = request.form.get("content")
    user_id = session["user"]

    cursor = conn.cursor()

    # 🔥 đúng với DB của bạn (không có title)
    cursor.execute("""
        INSERT INTO Discussions (content, user_id)
        VALUES (?, ?)
    """, (content, user_id))

    conn.commit()

    return redirect("/discussion")


# =========================
# Comment
# =========================
@discussion_bp.route("/comment", methods=["POST"])
def comment():

    if "user" not in session:
        return redirect("/login")

    user_id = session["user"]
    discussion_id = request.form.get("discussion_id")
    content = request.form.get("content")

    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO Comments (discussion_id, user_id, content)
        VALUES (?, ?, ?)
    """, (discussion_id, user_id, content))

    conn.commit()

    return redirect("/discussion")


# =========================
# Like bài viết
# =========================
@discussion_bp.route("/like/<int:id>")
def like(id):

    if "user" not in session:
        return redirect("/login")

    user_id = session["user"]
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM likes WHERE user_id=? AND discussion_id=?",
        (user_id, id)
    )
    existing = cursor.fetchone()

    if existing:
        cursor.execute(
            "DELETE FROM likes WHERE user_id=? AND discussion_id=?",
            (user_id, id)
        )
    else:
        cursor.execute(
            "INSERT INTO likes (user_id, discussion_id) VALUES (?, ?)",
            (user_id, id)
        )

    conn.commit()

    return redirect("/discussion")