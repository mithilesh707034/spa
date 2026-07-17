from django.contrib import admin

# Register your models here.
from .models import *
admin.site.register((State, City, Contractor, Lead, Blog, Contact, BlogCategory))