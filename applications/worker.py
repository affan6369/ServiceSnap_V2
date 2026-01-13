from celery import Celery
from flask import current_app as app

celery=Celery("ServiceSnap App Task Handler")

class ContextTask(celery.Task):
    def __call__(self, *args, **kwargs):
        with app.app_context():
            return self.run(*args, **kwargs)

celery.conf.update(
    timezone="Asia/Kolkata",
    broker_url="redis://127.0.0.1:6379/1",
    result_backend="redis://127.0.0.1:6379/2"
)
celery.Task = ContextTask