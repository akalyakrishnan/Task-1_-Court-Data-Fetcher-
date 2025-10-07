from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class CaseQuery(db.Model):
    __tablename__ = 'case_query'
    id = db.Column(db.Integer, primary_key=True)
    state = db.Column(db.String(50))
    district = db.Column(db.String(50))
    case_type = db.Column(db.String(50))
    case_number = db.Column(db.String(20))
    year = db.Column(db.String(10))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

class CaseResult(db.Model):
    __tablename__ = 'case_result'
    id = db.Column(db.Integer, primary_key=True)
    query_id = db.Column(db.Integer, db.ForeignKey('case_query.id'))
    query = db.relationship('CaseQuery', backref=db.backref('results', lazy=True))
    parties = db.Column(db.Text)
    filing_date = db.Column(db.String(50))
    next_hearing = db.Column(db.String(50))
    case_status = db.Column(db.String(100))
    screenshot_path = db.Column(db.String(200))
