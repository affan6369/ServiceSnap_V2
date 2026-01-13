from applications.api import db, app, create_admin_user
from applications.task import daily_reminder_for_service_professional, monthly_report_for_user
from applications.worker import  celery, ContextTask

if __name__ == '__main__':
    db.create_all()
    create_admin_user()
    app.run(debug=True)