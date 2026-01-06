from django.shortcuts import render, redirect
from .models import Candidate, Job, Skill, Category, Application
from .utils import calculate_match
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth import views as auth_views

# =========================
# LANDING PAGE / AUTH HOME
# =========================
def auth_home(request):
    """
    Shows the login/signup page with buttons like Facebook/Instagram.
    """
    return render(request, "portal_app/auth_home.html")


# =========================
# SIGNUP VIEW
# =========================
def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        is_candidate = request.POST.get("is_candidate") == "on"

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return redirect("home")

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists!")
            return redirect("home")

        user = User.objects.create_user(username=username, password=password)

        # Create candidate with default experience = 0
        if is_candidate:
            Candidate.objects.create(user=user, name=username, phone="", experience=0.0)

        login(request, user)
        return redirect("candidate_list" if is_candidate else "job_list")

    return redirect("home")


# =========================
# LOGIN VIEW
# =========================
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            if hasattr(user, "candidate"):
                return redirect("candidate_list")
            else:
                return redirect("job_list")
        else:
            messages.error(request, "Invalid username or password!")
            return redirect("home")
    return redirect("home")


# =========================
# CANDIDATE LIST VIEW
# =========================
@login_required
def candidate_list(request):
    user = request.user
    candidate_obj, _ = Candidate.objects.get_or_create(
        user=user, defaults={"name": user.username, "phone": "", "experience": 0.0}
    )

    selected_category = request.POST.get('category')

    # UPDATE candidate if form submitted
    if request.method == 'POST' and request.POST.get('experience') and not request.POST.get('action'):
        candidate_obj.name = request.POST.get('name')
        candidate_obj.phone = request.POST.get('phone')
        candidate_obj.experience = float(request.POST.get('experience'))
        candidate_obj.category_id = request.POST.get('category') or None
        candidate_obj.save()
        candidate_obj.skills.set(request.POST.getlist('skills'))

    candidates = [candidate_obj]
    categories = Category.objects.all()
    jobs = Job.objects.all()
    skills = Skill.objects.filter(category__id=selected_category) if selected_category else Skill.objects.none()

    # MATCHES
    candidate_matches = {}
    for candidate in candidates:
        matches = []
        if candidate.category:
            for job in jobs.filter(category=candidate.category):
                job_skills = job.required_skills.all()
                matches.append((job, round(calculate_match(candidate, job), 2)))
        candidate_matches[candidate.id] = matches

    # APPLICATIONS
    applications = {}
    for app in Application.objects.all():
        applications.setdefault(app.candidate.id, {})
        applications[app.candidate.id][app.job.id] = {
            "status": app.status,
            "message": app.interview_message or "-"
        }

    # Ensure every candidate has a dict to avoid NoneType errors
    for candidate in candidates:
        applications.setdefault(candidate.id, {})

    return render(request, 'portal_app/candidate_list.html', {
        'candidates': candidates,
        'categories': categories,
        'skills': skills,
        'candidate_matches': candidate_matches,
        'selected_category': selected_category,
        'applications': applications,
    })


# =========================
# JOB LIST VIEW
# =========================
@login_required
def job_list(request):
    user = request.user
    jobs = Job.objects.filter(user=user)

    selected_category = request.POST.get('category')
    categories = Category.objects.all()
    skills = Skill.objects.filter(category__id=selected_category) if selected_category else Skill.objects.none()

    # RECRUITER ACTIONS
    if request.method == 'POST' and request.POST.get('action'):
        app, _ = Application.objects.get_or_create(
            candidate_id=request.POST.get('candidate_id'),
            job_id=request.POST.get('job_id')
        )
        action = request.POST.get('action')
        if action == "shortlist":
            app.status = "Shortlisted"
            app.interview_message = ""
        elif action == "interview":
            app.status = "Interview Scheduled"
            app.interview_message = request.POST.get('interview_message')
        elif action == "reject":
            app.status = "Rejected"
            app.interview_message = ""
        app.save()
        return redirect('job_list')

    # CREATE JOB
    if request.method == 'POST' and request.POST.get('required_experience') and not request.POST.get('action'):
        job = Job.objects.create(
            title=request.POST.get('title'),
            organization_name=request.POST.get('organization_name'),
            organization_phone=request.POST.get('organization_phone'),
            required_experience=float(request.POST.get('required_experience')),
            category_id=request.POST.get('category') or None,
            user=user
        )
        job.required_skills.set(request.POST.getlist('skills'))
        return redirect('job_list')

    # JOB MATCHES
    job_matches = {}
    for job in jobs:
        matches = []
        for app in Application.objects.filter(job=job):
            matches.append((app.candidate, round(calculate_match(app.candidate, job), 2)))
        job_matches[job.id] = matches

    # APPLICATIONS
    applications = {}
    for app in Application.objects.all():
        applications.setdefault(app.candidate.id, {})
        applications[app.candidate.id][app.job.id] = {
            "status": app.status,
            "message": app.interview_message or "-"
        }

    return render(request, 'portal_app/job_list.html', {
        'jobs': jobs,
        'categories': categories,
        'skills': skills,
        'job_matches': job_matches,
        'selected_category': selected_category,
        'applications': applications,
    })


# =========================
# APPLY JOB
# =========================
@login_required
def apply_job(request, job_id, candidate_id):
    Application.objects.get_or_create(
        job_id=job_id,
        candidate_id=candidate_id
    )
    return redirect('candidate_list')
