from flask import Blueprint, render_template, request, redirect, session, current_app, jsonify, send_file
import os
import time
from werkzeug.utils import secure_filename
from database import conn

submission_bp = Blueprint("submission", __name__)

# ======================
# NỘP BÀI
# ======================
@submission_bp.route("/submit/<int:competition_id>", methods=["GET", "POST"])
def submit(competition_id):

    if not session.get("user"):
        return redirect("/login")

    user_id = session.get("user")
    cursor = conn.cursor()

    # 🔒 KIỂM TRA ĐÃ THAM GIA CHƯA
    cursor.execute("""
        SELECT * FROM competition_participants
        WHERE user_id=? AND competition_id=?
    """, (user_id, competition_id))

    check = cursor.fetchone()

    if not check:
        cursor.close()
        return jsonify({
            "status": "error",
            "message": "❌ Bạn chưa tham gia cuộc thi này!"
        })

    # ======================
    # XỬ LÝ NỘP FILE
    # ======================
    if request.method == "POST":

        if "file" not in request.files:
            return jsonify({"status": "error", "message": "❌ Không có file"})

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"status": "error", "message": "❌ Chưa chọn file"})

        filename = str(int(time.time())) + "_" + secure_filename(file.filename)

        upload_folder = current_app.config["UPLOAD_FOLDER"]
        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)
        file.save(filepath)

        # kiểm tra đã nộp chưa
        cursor.execute("""
            SELECT * FROM submissions 
            WHERE user_id=? AND competition_id=?
        """, (user_id, competition_id))

        exist = cursor.fetchone()

        if exist:
            cursor.execute("""
                UPDATE submissions
                SET file_path=?, submitted_at=GETDATE()
                WHERE user_id=? AND competition_id=?
            """, (filepath, user_id, competition_id))
        else:
            cursor.execute("""
                INSERT INTO submissions(user_id, competition_id, file_path)
                VALUES (?, ?, ?)
            """, (user_id, competition_id, filepath))

        conn.commit()
        cursor.close()

        return jsonify({
            "status": "success",
            "message": "🎉 Nộp bài thành công!"
        })

    cursor.close()
    return render_template("submit.html", competition_id=competition_id)


# ======================
# XEM BÀI ĐÃ NỘP
# ======================
@submission_bp.route("/my-submissions")
def my_submissions():

    if not session.get("user"):
        return redirect("/login")

    user_id = session.get("user")

    cursor = conn.cursor()
    cursor.execute("SELECT * FROM submissions WHERE user_id=?", (user_id,))
    data = cursor.fetchall()
    cursor.close()

    return render_template("my_submissions.html", data=data)


# ======================
# DOWNLOAD FILE
# ======================
@submission_bp.route("/download/<int:id>")
def download_submission(id):

    if not session.get("user"):
        return redirect("/login")

    cursor = conn.cursor()
    cursor.execute("SELECT file_path FROM submissions WHERE id=?", (id,))
    row = cursor.fetchone()
    cursor.close()

    if not row:
        return "File không tồn tại"

    return send_file(row.file_path, as_attachment=True)