from django.contrib import admin
from .models import Candidate, Job, Application, Skill, Category

admin.site.register(Candidate)
admin.site.register(Job)
admin.site.register(Skill)
admin.site.register(Category)
admin.site.register(Application)  