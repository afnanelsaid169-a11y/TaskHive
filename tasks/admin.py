from django.contrib import admin
from .models import Task, Bid

# كدا سجلنا الموديلين عشان يظهروا في الـ admin
admin.site.register(Task)
admin.site.register(Bid)
