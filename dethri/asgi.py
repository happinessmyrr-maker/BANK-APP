"""ASGI config for DeThri project."""

import os
from django.core.asgi import get_asgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'dethri.settings')
application = get_asgi_application()
