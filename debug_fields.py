
import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'projeto_sorteio.settings')
django.setup()

from core.forms import ContribuinteCreationForm

form = ContribuinteCreationForm()
print("Form Fields:", list(form.fields.keys()))
