from django.db import models
from django.contrib.auth.models import User

# =========================
# Skill Model
# =========================
class Skill(models.Model):
    name = models.CharField(max_length=100)

    def __str__(self):
        return self.name


# =========================
# Category Model
# =========================
class Category(models.Model):
    name = models.CharField(max_length=100)
    skills = models.ManyToManyField(Skill, blank=True)

    def __str__(self):
        return self.name


# =========================
# Candidate Model
# =========================
class Candidate(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)  # linked to auth user
    name = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)   # ✅ candidate phone
    experience = models.FloatField(default=0)
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True
    )
    skills = models.ManyToManyField(Skill, blank=True)

    def __str__(self):
        return self.name


# =========================
# Job Model
# =========================
class Job(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)  # recruiter who posted
    title = models.CharField(max_length=100)
    organization_name = models.CharField(max_length=200)   # ✅ org name
    organization_phone = models.CharField(max_length=20)   # ✅ org phone
    required_experience = models.FloatField()
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL, null=True, blank=True
    )
    required_skills = models.ManyToManyField(Skill, blank=True)

    def __str__(self):
        return self.title


# =========================
# Application Model
# =========================
class Application(models.Model):
    STATUS_CHOICES = (
        ('Applied', 'Applied'),
        ('Shortlisted', 'Shortlisted'),
        ('Interview Scheduled', 'Interview Scheduled'),
        ('Rejected', 'Rejected'),
    )

    candidate = models.ForeignKey(Candidate, on_delete=models.CASCADE)
    job = models.ForeignKey(Job, on_delete=models.CASCADE)
    status = models.CharField(
        max_length=30, choices=STATUS_CHOICES, default='Applied'
    )
    interview_message = models.TextField(blank=True, null=True)

    class Meta:
        unique_together = ('candidate', 'job')

    def __str__(self):
        return f"{self.candidate.name} -> {self.job.title} ({self.status})"
