from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_required

from app import db
from app.constants import REPAIR_CUSTOMERS, REPAIR_LOCATION_SHELF, REPAIR_RESOURCE, REPAIR_STATUS
from app.models import RepairJob

bp = Blueprint("repair", __name__, url_prefix="/repair")


def _parse_date(value):
    if not value:
        return None
    try:
        return datetime.strptime(value, "%Y-%m-%d").date()
    except ValueError:
        return None


def _apply_form(job, form):
    job.job_no = form.get("job_no", "").strip()
    job.sales_pic = form.get("sales_pic", "").strip()
    job.customer = form.get("customer", "").strip()
    job.po_no = form.get("po_no", "").strip()
    job.service_report_no = form.get("service_report_no", "").strip()
    job.type = form.get("type", "").strip()
    job.part_number = form.get("part_number", "").strip()
    job.serial_number = form.get("serial_number", "").strip()
    job.qty = form.get("qty", "").strip()
    job.in_date = _parse_date(form.get("in_date"))
    job.status = form.get("status", "").strip()
    job.out_date = _parse_date(form.get("out_date"))
    job.resource = form.get("resource", "").strip()
    job.location_shelf = form.get("location_shelf", "").strip()
    job.note = form.get("note", "").strip()
    job.oem = form.get("oem", "").strip()
    job.department = form.get("department", "").strip()
    job.remarks = form.get("remarks", "").strip()
    job.location = form.get("location", "").strip()
    job.due = form.get("due", "").strip()
    job.user_name = form.get("user_name", "").strip()
    job.updated_by = current_user.display_name or current_user.username


@bp.route("/")
@login_required
def list_view():
    jobs = RepairJob.query.order_by(RepairJob.updated_at.desc()).all()
    return render_template(
        "repair_list.html",
        jobs=jobs,
        status_options=REPAIR_STATUS,
        customer_options=REPAIR_CUSTOMERS,
        resource_options=REPAIR_RESOURCE,
        location_options=REPAIR_LOCATION_SHELF,
    )


@bp.route("/add", methods=["POST"])
@login_required
def add():
    job = RepairJob()
    _apply_form(job, request.form)
    db.session.add(job)
    db.session.commit()
    flash("Repair job added", "success")
    return redirect(url_for("repair.list_view"))


@bp.route("/<int:job_id>/edit", methods=["POST"])
@login_required
def edit(job_id):
    job = db.session.get(RepairJob, job_id)
    if not job:
        flash("Job not found", "error")
        return redirect(url_for("repair.list_view"))
    _apply_form(job, request.form)
    db.session.commit()
    flash("Repair job updated", "success")
    return redirect(url_for("repair.list_view"))


@bp.route("/<int:job_id>/delete", methods=["POST"])
@login_required
def delete(job_id):
    job = db.session.get(RepairJob, job_id)
    if job:
        db.session.delete(job)
        db.session.commit()
        flash("Repair job deleted", "success")
    return redirect(url_for("repair.list_view"))
