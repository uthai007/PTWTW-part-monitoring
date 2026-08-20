from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required, login_user, logout_user
from werkzeug.security import check_password_hash, generate_password_hash

from app import db
from app.models import User

bp = Blueprint("auth", __name__)


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for("main.dashboard"))
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            next_url = request.args.get("next")
            return redirect(next_url or url_for("main.dashboard"))
        flash("Invalid username or password", "error")
    return render_template("login.html")


@bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))


@bp.route("/users")
@login_required
def users():
    if not current_user.is_admin:
        flash("Admin access required", "error")
        return redirect(url_for("main.dashboard"))
    all_users = User.query.order_by(User.username).all()
    return render_template("users.html", users=all_users)


@bp.route("/users/add", methods=["POST"])
@login_required
def add_user():
    if not current_user.is_admin:
        flash("Admin access required", "error")
        return redirect(url_for("main.dashboard"))

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    display_name = request.form.get("display_name", "").strip()
    is_admin = bool(request.form.get("is_admin"))

    if not username or not password:
        flash("Username and password are required", "error")
        return redirect(url_for("auth.users"))
    if User.query.filter_by(username=username).first():
        flash("That username already exists", "error")
        return redirect(url_for("auth.users"))

    user = User(
        username=username,
        display_name=display_name or username,
        password_hash=generate_password_hash(password),
        is_admin=is_admin,
    )
    db.session.add(user)
    db.session.commit()
    flash(f"User '{username}' created", "success")
    return redirect(url_for("auth.users"))


@bp.route("/users/<int:user_id>/delete", methods=["POST"])
@login_required
def delete_user(user_id):
    if not current_user.is_admin:
        flash("Admin access required", "error")
        return redirect(url_for("main.dashboard"))
    if user_id == current_user.id:
        flash("You can't delete your own account", "error")
        return redirect(url_for("auth.users"))

    user = db.session.get(User, user_id)
    if user:
        db.session.delete(user)
        db.session.commit()
        flash("User deleted", "success")
    return redirect(url_for("auth.users"))


@bp.route("/account/password", methods=["POST"])
@login_required
def change_password():
    current_password = request.form.get("current_password", "")
    new_password = request.form.get("new_password", "")

    if not check_password_hash(current_user.password_hash, current_password):
        flash("Current password is incorrect", "error")
    elif len(new_password) < 6:
        flash("New password must be at least 6 characters", "error")
    else:
        current_user.password_hash = generate_password_hash(new_password)
        db.session.commit()
        flash("Password updated", "success")
    return redirect(url_for("main.dashboard"))
