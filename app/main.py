from flask import Blueprint, render_template
from flask_login import login_required

from app.models import Component, RepairJob, StockItem

bp = Blueprint("main", __name__)

CLOSED_STATUSES = {"Done", "Closed", "Delivered", "Installed"}


@bp.route("/")
@login_required
def dashboard():
    stats = {
        "stock_count": StockItem.query.count(),
        "repair_open": RepairJob.query.filter(RepairJob.status.notin_(CLOSED_STATUSES)).count(),
        "repair_total": RepairJob.query.count(),
        "component_count": Component.query.count(),
    }
    return render_template("dashboard.html", stats=stats)
