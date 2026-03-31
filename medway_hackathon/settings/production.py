import os
import sentry_sdk

from medway_hackathon.settings.base import *

SECRET_KEY = os.getenv("DJANGO_SECRET_KEY")

DEBUG = False

ALLOWED_HOSTS = ["*"]

CORS_ALLOWED_ORIGINS = ["*"]


sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    environment="production",
)
