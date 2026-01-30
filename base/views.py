import os
import uuid
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.core.files.storage import default_storage
from django.contrib.auth.models import User

from .models import File, UserProfile, DownloadLog
from Kopy_Share import settings


def index(request):
    context = {"active_nav": "home", "user": request.user}

    if request.method == "POST" and request.FILES.get("file"):
        random_uuid = uuid.uuid4()
        uploaded_file = request.FILES["file"]

        file_name, file_extension = os.path.splitext(uploaded_file.name)
        filename = f"{random_uuid}{file_extension}"
        folder = os.path.join(settings.MEDIA_ROOT, "file/")
        os.makedirs(folder, exist_ok=True)

        file_path = os.path.join(folder, filename)
        with open(file_path, "wb") as f:
            for chunk in uploaded_file.chunks():
                f.write(chunk)

        try:
            fileobject = File.objects.create(
                uuid=random_uuid,
                file=uploaded_file,
                name=file_name,
                path=file_path,
                ip_address=request.META.get("REMOTE_ADDR"),
                user=request.user if request.user.is_authenticated else None,
            )
        except Exception as e:
            context["error"] = f"Couldn’t upload file: {str(e)}"
            return render(request, "index.html", context)

        request.session["last_file_name"] = uploaded_file.name
        request.session["last_request_code"] = fileobject.request_code

        context["request_code"] = fileobject.request_code
        return render(request, "index.html", context)

    elif request.method == "GET" and request.GET.get("request_code"):
        request_code = request.GET.get("request_code")
        try:
            obj = File.objects.get(request_code=request_code)
            return FileResponse(open(obj.path, "rb"), as_attachment=True, filename=obj.file.name)
        except File.DoesNotExist:
            context["error"] = "Request doesn't exist"

    return render(request, "index.html", context)


@login_required
def dashboard(request):
    files = File.objects.filter(user=request.user).order_by('-created_at')
    profile = UserProfile.objects.filter(user=request.user).first()
    return render(request, "dashboard.html", {
        "files": files,
        "profile": profile,
        "active_nav": "dashboard"
    })


def login_user(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            return redirect("dashboard")
        return render(request, "login.html", {"error": "Invalid credentials"})

    return render(request, "login.html", {"active_nav": "login"})


def logout_user(request):
    logout(request)
    return redirect("index")


def register(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        first_name = request.POST.get("firstName")
        email = request.POST.get("email")

        user = User.objects.create_user(username=username, password=password, email=email, first_name=first_name)
        UserProfile.objects.create(
            user=user,
            full_name=first_name,
            email=email,
            ip_address=request.META.get('REMOTE_ADDR')
        )
        login(request, user)
        return redirect("dashboard")

    return render(request, "register.html", {"active_nav": "register"})


@csrf_exempt
def upload_view(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']

        # Prevent same file reupload
        if request.session.get('last_file_name') == uploaded_file.name:
            return JsonResponse({'code': request.session.get('last_request_code')})

        if uploaded_file.size > 2 * 1024 ** 3:
            return JsonResponse({'error': 'File > 2GB not allowed.'})

        file_name, ext = os.path.splitext(uploaded_file.name)
        new_code = str(uuid.uuid4().int)[:6]
        saved_path = default_storage.save(f'files/{uuid.uuid4()}{ext}', uploaded_file)
        stored_path = default_storage.path(saved_path)

        new_file = File.objects.create(
            user=request.user if request.user.is_authenticated else None,
            file=saved_path,
            name=uploaded_file.name,
            path=stored_path,
            request_code=new_code,
            ip_address=request.META.get('REMOTE_ADDR')
        )

        request.session['last_file_name'] = uploaded_file.name
        request.session['last_request_code'] = new_code

        return JsonResponse({'code': new_code})

    return JsonResponse({'error': 'Invalid request'})


def download(request, code):
    file_obj = get_object_or_404(File, request_code=code)

    DownloadLog.objects.create(file=file_obj, ip_address=request.META.get('REMOTE_ADDR'))

    try:
        response = FileResponse(open(file_obj.path, 'rb'), as_attachment=True, filename=file_obj.name)
    except FileNotFoundError:
        return render(request, "index.html", {"error": "File not found or already deleted."})

    file_obj.delete()  # Delete after successful download
    return response


def about(request):
    return render(request, "about.html", {"active_nav": "about"})


def services(request):
    return render(request, "services.html", {"active_nav": "services"})


def contact(request):
    return render(request, "contact.html", {"active_nav": "contact"})


def animation(request):
    return render(request, "animation.html", {"active_nav": "animation"})
