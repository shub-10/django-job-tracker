from typing import Any
from django.http import JsonResponse
from django.contrib.auth import authenticate, login 
from .models import User, JobPost, Application
import json
from django.views.decorators.http import require_GET, require_POST
from django.db import IntegrityError
Allowed_Roles = [User.Role.CANDIDATE, User.Role.RECRUITER]


def health_check(request) -> JsonResponse:
    return JsonResponse({"status": "ok"})

def require_role(role):
    def decorator(view):
        def wrapper(request, *args, **kwargs):
            if request.user.role != role:
                return JsonResponse({"error":"User is not a " + role}, status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


def require_auth(view):
    def wrapper(request, *args, **kwargs):
        if request.user.is_authenticated:
            return view(request, *args, **kwargs)
        else:
            return JsonResponse({"error":"Unauthorized user"}, status=401)
    return wrapper

@require_POST
def signup(request) -> JsonResponse:
    try:
        data = json.loads(request.body)
        email = data.get("email")
        password = data.get("password")
        role = data.get("role")
        
        if not email or not password or not role:
            return JsonResponse({"error": "Missing required fields"}, status=400)
        if role not in Allowed_Roles:
            return JsonResponse({"error": "Invalid role"}, status=400)
        if User.objects.filter(email=email).exists():
            return JsonResponse({"error": "Email already exists"}, status=400)

        user = User.objects.create_user(username=email,email=email, password=password, role=role)
        return JsonResponse({"id":user.id,"message":"User created successfully"}, status=201)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)
    except KeyError:
        return JsonResponse({"error": "Missing required fields"}, status=400)
    except Exception as e:
        return JsonResponse({"error": str(e)}, status=500)

@require_POST
def login_user(request) -> JsonResponse:
        data = json.loads(request.body)
        email = data.get("email")
        password = data.get("password")
        if not email or not password:
            return JsonResponse({"error": "Missing required fields"}, status=400)
        user = authenticate(request, email=email, password=password)
        # print("user is", user.id, user.email, user.role)
        
        if user is None:
            return JsonResponse({"error": "Invalid credentials"}, status=400)
        login(request, user)
        return JsonResponse({"id":user.id, "role":user.role, "message":"User logged in successfully"}, status=200)
   

@require_GET
def get_job_posts(request) -> JsonResponse:
    jobPosts = JobPost.objects.all().values()
    return JsonResponse({"jobPosts": list(jobPosts)}, status=200)

@require_POST
@require_auth
@require_role(User.Role.RECRUITER)
def create_job_post(request) -> JsonResponse:
    try:
        data = json.loads(request.body)

        title = data.get("title")
        company = data.get("company")
        experience = data.get("experience")
        description = data.get("description")
        location = data.get("location")
        postedBy = request.user

        if not title or not description or not location or not company:
            return JsonResponse({"error": "Missing required fields"}, status=400)
        if location.strip().lower() not in JobPost.Location.values:
            return JsonResponse({"error":"Invalid location"}, status=400)
        if JobPost.objects.filter(posted_by=postedBy, title=title, company=company, location=location, experience=experience).exists():
            return JsonResponse({"error":"Job post already exists"}, status=409)
        
        jobPost = JobPost.objects.create(title=title, company=company, experience=experience, description=description, location=location, posted_by=postedBy)
        return JsonResponse({"id":jobPost.id,"message":"Job post created successfully"}, status=201)
    except IntegrityError:
        return JsonResponse({"error":"Job post already exists"}, status=409)
    except json.JSONDecodeError:
        return JsonResponse({"error":"Invalid JSON"}, status=400)


@require_POST
@require_auth
@require_role(User.Role.CANDIDATE)
def apply_for_job(request, job_post_id) -> JsonResponse:

    try:
        jobPost = JobPost.objects.filter(id=job_post_id).first()

        if jobPost is None:
            return JsonResponse({"error":"Job post not found"}, status=404)
        if Application.objects.filter(job_post=jobPost, user=request.user).exists():
            return JsonResponse({"error":"You have already applied for this job"}, status=409)

        phone = request.POST.get("phone")
        resume = request.FILES.get("resume")
        if not resume:
            return JsonResponse({"error":"Resume is required"}, status=400)
        if resume.content_type != "application/pdf" or not resume.name.endswith(".pdf"):
            return JsonResponse({"error":"Resume must be a PDF"}, status=400)
        if resume.size > 10 * 1024 * 1024:
            return JsonResponse({"error":"Resume is too large"}, status=400)
        if not phone:
            return JsonResponse({"error":"Phone is required"}, status=400)
        if not phone.isdigit():
            return JsonResponse({"error":"Phone is not a number"}, status=400)
        if len(phone) != 10:
            return JsonResponse({"error":"Phone is not a valid number"}, status=400)

        Application.objects.create(job_post=jobPost, user=request.user, phone=phone, resume=resume)
        return JsonResponse({"message":"Application submitted successfully"}, status=201)
    except IntegrityError:
        return JsonResponse({"error":"You have already applied for this job"}, status=409)


@require_GET
@require_auth
@require_role(User.Role.CANDIDATE)
def get_my_applications(request) -> JsonResponse:
       
        userApplications = Application.objects.filter(user=request.user).values()

        return JsonResponse({"user applications": list[Any](userApplications)}, status=200)
    


@require_GET
@require_auth
@require_role(User.Role.RECRUITER)
def get_job_posts_by_me(request) -> JsonResponse:
        
    jobs = JobPost.objects.filter(posted_by=request.user).values()
    return JsonResponse({"jobs": list[Any](jobs)}, status=200)
   

@require_GET
@require_auth
@require_role(User.Role.RECRUITER)
def get_applications_for_job_post(request, job_post_id) -> JsonResponse:
    
    jobPost = JobPost.objects.filter(id=job_post_id).first()
    if jobPost is None:
        return JsonResponse({"error":"Job post not found"}, status=404)
    if jobPost.posted_by != request.user:
        return JsonResponse({"error": "You are not the recruiter of the job post"}, status=403)
    applications = Application.objects.filter(job_post=job_post_id).values()

    return JsonResponse({"applications": list[Any](applications)}, status=200)

    
@require_POST
@require_auth
@require_role(User.Role.RECRUITER)
def update_application_status(request, application_id) -> JsonResponse:
    
    application = Application.objects.filter(id=application_id).first()
    if application is None:
        return JsonResponse({"error": "Application not found"}, status=404)
    if application.job_post.posted_by != request.user:
        return JsonResponse({"error": "You are not the recruiter of the job post"}, status=403)

    try:
        data = json.loads(request.body)
        
        currentStatus = data.get("currentStatus")
        if currentStatus not in Application.Status.values:
            return JsonResponse({"error": "Missing required fields"}, status=400)

        if currentStatus != application.status:
            application.status = currentStatus
            application.save()
            return JsonResponse({"message": "Application status updated successfully"}, status=200)
        else:
            return JsonResponse({"message": "Application status is already updated"}, status=400)

    except json.JSONDecodeError:
        return  JsonResponse({"error": "Invalid JSON"}, status=400)

    