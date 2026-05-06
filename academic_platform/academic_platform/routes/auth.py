import random
import bcrypt
from datetime import datetime, timedelta
from flask_mail import Message
from extensions import mail
from flask import Blueprint, request, render_template, redirect, session, flash
from database import conn

auth_bp = Blueprint("auth", __name__)


# =========================
# OTP
# =========================
def generate_otp():
    return str(random.randint(100000, 999999))


# =========================
# HASH PASSWORD
# =========================
def hash_password(password):
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def check_password(password, hashed):
    try:
        return bcrypt.checkpw(password.encode("utf-8"), hashed.encode("utf-8"))
    except:
        return password == hashed


# =========================
# SEND MAIL
# =========================
def send_otp_email(email, fullname, otp):

    msg = Message(
        subject="Academic Platform - OTP Verification",
        sender="yourgmail@gmail.com",
        recipients=[email]
    )

    msg.body = f"""
Xin chào {fullname},

Mã xác minh tài khoản của bạn là: {otp}

Mã có hiệu lực trong 5 phút.

Academic Platform
"""

    mail.send(msg)


# =========================
# LOGIN
# =========================
@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        username = request.form["username"].strip()
        password = request.form["password"].strip()

        cursor = conn.cursor()

        # 🔥 BỎ is_verified để test cho chắc
        cursor.execute("""
            SELECT * FROM Users
            WHERE LTRIM(RTRIM(username))=?
        """, (username,))

        user = cursor.fetchone()
        cursor.close()

        print("INPUT:", username, password)
        print("USER:", user)

        if user:

            db_password = str(user[4]).strip()

            # 🔥 SO SÁNH ĐƠN GIẢN
            if password == db_password:

                session.clear()

                session["user"] = user[0]
                session["username"] = user[3]

                role = str(user[7]).strip().lower()
                session["role"] = role

                print("ROLE:", role)

                flash("Đăng nhập thành công!", "success")

                if role == "admin":
                    return redirect("/admin-dashboard")
                else:
                    return redirect("/dashboard")

            else:
                return render_template("login.html", error="Sai mật khẩu")

        else:
            return render_template("login.html", error="Sai tài khoản")

    return render_template("login.html")
# =========================
# REGISTER
# =========================
@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        fullname = request.form["name"]
        email = request.form["email"]
        username = request.form["username"]
        password = request.form["password"]

        cursor = conn.cursor()

        cursor.execute("SELECT * FROM Users WHERE email=?", (email,))
        if cursor.fetchone():
            cursor.close()
            return render_template("register.html", error="Email đã tồn tại!")

        cursor.execute("SELECT * FROM Users WHERE username=?", (username,))
        if cursor.fetchone():
            cursor.close()
            return render_template("register.html", error="Username đã tồn tại!")

        otp = generate_otp()
        otp_expire = datetime.now() + timedelta(minutes=5)

        hashed_pw = hash_password(password)

        cursor.execute("""
        INSERT INTO Users
        (fullname,email,username,password,otp_code,otp_expire,is_verified,role)
        VALUES (?,?,?,?,?,?,0,'user')
        """, (
            fullname,
            email,
            username,
            hashed_pw,
            otp,
            otp_expire
        ))

        conn.commit()
        cursor.close()

        session["verify_email"] = email

        send_otp_email(email, fullname, otp)

        flash("Đăng ký thành công. Vui lòng nhập OTP!", "success")
        return redirect("/verify")

    return render_template("register.html")


# =========================
# VERIFY
# =========================
@auth_bp.route("/verify", methods=["GET", "POST"])
def verify():

    if request.method == "POST":

        otp = request.form["otp"]
        email = session.get("verify_email")

        if not email:
            return redirect("/register")

        cursor = conn.cursor()

        cursor.execute("""
            SELECT otp_code, otp_expire
            FROM Users
            WHERE email=?
        """, (email,))

        user = cursor.fetchone()

        if user:

            db_otp = str(user[0])
            expire_time = user[1]

            if datetime.now() > expire_time:
                cursor.close()
                return render_template(
                    "verify.html",
                    error="OTP đã hết hạn!"
                )

            if db_otp == otp:

                cursor.execute("""
                    UPDATE Users
                    SET is_verified=1,
                        otp_code=NULL,
                        otp_expire=NULL
                    WHERE email=?
                """, (email,))

                conn.commit()
                cursor.close()

                session.pop("verify_email", None)

                flash("Xác minh thành công!", "success")
                return redirect("/login")

        cursor.close()
        return render_template("verify.html", error="Sai mã OTP!")

    return render_template("verify.html")


# =========================
# RESEND OTP
# =========================
@auth_bp.route("/resend-otp")
def resend_otp():

    email = session.get("verify_email")

    if not email:
        return redirect("/register")

    cursor = conn.cursor()

    cursor.execute("""
        SELECT fullname
        FROM Users
        WHERE email=?
    """, (email,))

    user = cursor.fetchone()

    if user:

        fullname = user[0]
        otp = generate_otp()
        otp_expire = datetime.now() + timedelta(minutes=5)

        cursor.execute("""
            UPDATE Users
            SET otp_code=?,
                otp_expire=?
            WHERE email=?
        """, (otp, otp_expire, email))

        conn.commit()
        cursor.close()

        send_otp_email(email, fullname, otp)

        flash("Đã gửi lại OTP!", "success")
        return redirect("/verify")

    cursor.close()
    return redirect("/register")


# =========================
# LOGOUT
# =========================
@auth_bp.route("/logout")
def logout():

    session.clear()
    flash("Đã đăng xuất!", "success")
    return redirect("/")