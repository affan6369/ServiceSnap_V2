from celery.schedules import crontab
from datetime import datetime, timedelta
from sqlalchemy import and_
from .api import User, ServiceRequest
from .worker import celery
from jinja2 import Template 
from email.mime.multipart import MIMEMultipart 
from email.mime.text import MIMEText
import smtplib

def send_mail(reciever, subject, message, type):
    msg=MIMEMultipart()
    msg["From"] = "admin@gmail.com"
    msg["To"] = reciever
    msg["Subject"] = subject

    msg.attach(MIMEText(message, type))
    
    m = smtplib.SMTP(host="localhost", port=1025)
    m.login("admin@gmail.com","")
    m.send_message(msg)
    m.quit()
    return "Mail Sent Sucessfully!"

@celery.on_after_finalize.connect
def setup_periodic_tasks(sender, **kwargs):

    sender.add_periodic_task(crontab(minute=0, hour=18, day_of_month='*'), daily_reminder_for_service_professional.s())
    sender.add_periodic_task(crontab(day_of_month=1, month_of_year='*'), monthly_report_for_user.s())

    sender.add_periodic_task(20, daily_reminder_for_service_professional.s(), name='Reminder') 
    sender.add_periodic_task(20, monthly_report_for_user.s(), name='Report')


@celery.task
def daily_reminder_for_service_professional():
    service_professionals = User.query.filter_by(user_type = 'service professional').all()

    for sp in service_professionals:
        message = "Heyy! Visit ServiceSnap, check latest request and complete accepted requests."
        send_mail(sp.email, subject="Reminder from ServiceSnap", message=message, type='plain')

    return "Reminder sent to service professionals."


@celery.task
def monthly_report_for_user(): 
    customers = User.query.filter_by(user_type = 'customer').all()
    for customer in customers:
        service_requests = ServiceRequest.query.filter_by(user_id=customer.id).all()
        # Get the current date and calculate the start of the month
        now = datetime.now()
        start_of_month = now.replace(day=1)
        # Calculate the start of the next month and use it as the end date
        start_of_next_month = (start_of_month + timedelta(days=31)).replace(day=1)

        # Fetch customers
        customers = User.query.filter_by(user_type='customer').all()
        for customer in customers:
            # Filter service requests within the current month
            service_requests = ServiceRequest.query.filter(
                and_(
                    ServiceRequest.user_id == customer.id,
                    ServiceRequest.date_of_request >= start_of_month,
                    ServiceRequest.date_of_request < start_of_next_month
                )
            ).all()
        if service_requests:
            service_details = []
            for request in service_requests:
                request_details = []
                request_details.append(request.service.name)
                request_details.append(request.status) 
                request_details.append(request.service.price) 
                request_details.append(request.service_professional.name)  
                request_details.append(request.date_of_request) 
                request_details.append(request.date_of_completion)  
                service_details.append(request_details)

            with open("src/report_template.html") as fileTemp:
                template = Template(fileTemp.read())
                html_report = template.render(service_details=service_details)
            send_mail(customer.email, subject="ServiceSnap: Monthly Service Report", message=html_report, type='html')

    return "Monthly report sent to the customers."
