from datetime import datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash

from app import db


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    display_name = db.Column(db.String(128))
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)


class StockItem(db.Model):
    """Parts for sale / general stock (TW stock, Hitachi Jig, KLA stock, ...)."""

    id = db.Column(db.Integer, primary_key=True)
    part_number = db.Column(db.String(128))
    part_name = db.Column(db.String(256))
    qty = db.Column(db.Float, default=0)
    unit = db.Column(db.String(32))
    category = db.Column(db.String(128))
    status = db.Column(db.String(64))
    model = db.Column(db.String(128))
    source = db.Column(db.String(128))  # "From"
    location = db.Column(db.String(128))
    remarks = db.Column(db.Text)
    date_updated = db.Column(db.Date)
    updated_by = db.Column(db.String(128))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class RepairJob(db.Model):
    """Repair / exchange tracking (Repair Tracking List, Hitachi Parts In & Out)."""

    id = db.Column(db.Integer, primary_key=True)
    job_no = db.Column(db.String(32))
    sales_pic = db.Column(db.String(128))
    customer = db.Column(db.String(128))
    po_no = db.Column(db.String(128))
    service_report_no = db.Column(db.String(128))
    type = db.Column(db.String(256))
    part_number = db.Column(db.String(128))
    serial_number = db.Column(db.String(128))
    qty = db.Column(db.String(32))
    in_date = db.Column(db.Date)
    status = db.Column(db.String(64))
    out_date = db.Column(db.Date)
    resource = db.Column(db.String(64))
    location_shelf = db.Column(db.String(128))
    note = db.Column(db.Text)
    oem = db.Column(db.String(128))
    department = db.Column(db.String(128))
    remarks = db.Column(db.Text)
    location = db.Column(db.String(128))
    due = db.Column(db.String(64))
    user_name = db.Column(db.String(128))
    updated_by = db.Column(db.String(128))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class Component(db.Model):
    """Electronic component bin/drawer catalog (Inventory_components)."""

    id = db.Column(db.Integer, primary_key=True)
    cabinet = db.Column(db.String(64))
    drawer_no = db.Column(db.String(32))
    component_name = db.Column(db.String(256))
    qty = db.Column(db.Float, nullable=True)
    category = db.Column(db.String(128))
    notes = db.Column(db.Text)
    updated_by = db.Column(db.String(128))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
