from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.constants import COMPONENT_CATEGORIES
from app.models import Component

bp = Blueprint("components", __name__, url_prefix="/components")


def _apply_form(item, form):
    item.cabinet = form.get("cabinet", "").strip()
    item.drawer_no = form.get("drawer_no", "").strip()
    item.component_name = form.get("component_name", "").strip()
    qty_raw = form.get("qty", "").strip()
    item.qty = float(qty_raw) if qty_raw else None
    item.category = form.get("category", "").strip()
    item.notes = form.get("notes", "").strip()
    item.updated_by = current_user.display_name or current_user.username


@bp.route("/")
@login_required
def list_view():
    items = Component.query.order_by(Component.cabinet, Component.drawer_no).all()
    return render_template("components_list.html", items=items, category_options=COMPONENT_CATEGORIES)


@bp.route("/add", methods=["POST"])
@login_required
def add():
    item = Component()
    _apply_form(item, request.form)
    db.session.add(item)
    db.session.commit()
    flash("Component added", "success")
    return redirect(url_for("components.list_view"))


@bp.route("/<int:item_id>/edit", methods=["POST"])
@login_required
def edit(item_id):
    item = db.session.get(Component, item_id)
    if not item:
        flash("Component not found", "error")
        return redirect(url_for("components.list_view"))
    _apply_form(item, request.form)
    db.session.commit()
    flash("Component updated", "success")
    return redirect(url_for("components.list_view"))


@bp.route("/<int:item_id>/delete", methods=["POST"])
@login_required
def delete(item_id):
    item = db.session.get(Component, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Component deleted", "success")
    return redirect(url_for("components.list_view"))
