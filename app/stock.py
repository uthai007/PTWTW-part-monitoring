from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.constants import STOCK_CATEGORY, STOCK_STATUS
from app.models import StockItem

bp = Blueprint("stock", __name__, url_prefix="/stock")


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _apply_form(item, form):
    item.part_number = form.get("part_number", "").strip()
    item.part_name = form.get("part_name", "").strip()
    try:
        item.qty = float(form.get("qty") or 0)
    except ValueError:
        item.qty = 0
    item.unit = form.get("unit", "").strip()
    item.category = form.get("category", "").strip()
    item.status = form.get("status", "").strip()
    item.model = form.get("model", "").strip()
    item.source = form.get("source", "").strip()
    item.location = form.get("location", "").strip()
    item.remarks = form.get("remarks", "").strip()
    item.date_updated = _parse_date(form.get("date_updated"))
    item.updated_by = current_user.display_name or current_user.username


@bp.route("/")
@login_required
def list_view():
    items = StockItem.query.order_by(StockItem.updated_at.desc()).all()
    return render_template(
        "stock_list.html", items=items, status_options=STOCK_STATUS, category_options=STOCK_CATEGORY
    )


@bp.route("/add", methods=["POST"])
@login_required
def add():
    item = StockItem()
    _apply_form(item, request.form)
    db.session.add(item)
    db.session.commit()
    flash("Stock item added", "success")
    return redirect(url_for("stock.list_view"))


@bp.route("/<int:item_id>/edit", methods=["POST"])
@login_required
def edit(item_id):
    item = db.session.get(StockItem, item_id)
    if not item:
        flash("Item not found", "error")
        return redirect(url_for("stock.list_view"))
    _apply_form(item, request.form)
    db.session.commit()
    flash("Stock item updated", "success")
    return redirect(url_for("stock.list_view"))


@bp.route("/<int:item_id>/delete", methods=["POST"])
@login_required
def delete(item_id):
    item = db.session.get(StockItem, item_id)
    if item:
        db.session.delete(item)
        db.session.commit()
        flash("Stock item deleted", "success")
    return redirect(url_for("stock.list_view"))
