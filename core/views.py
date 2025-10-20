from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.http import Http404
from django.utils import timezone

from .models import Challenge, Participation
from .forms import ChallengeForm, ParticipationSubmitForm, SignUpForm
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth import update_session_auth_hash
from .forms import AdminProfileForm, ProfileForm
from django import forms

# ---------- صفحات عمومی ----------
def home(request):
    challenges = Challenge.objects.order_by("-created_at")[:5]
    today = timezone.localdate()
    for c in challenges:
        c.can_join_time = (not c.start_date or c.start_date <= today) and (not c.end_date or c.end_date >= today)
    return render(request, "core/home.html", {"challenges": challenges})

def challenge_list(request):
    challenges = Challenge.objects.order_by("-created_at")
    today = timezone.localdate()
    for c in challenges:
        c.can_join_time = (not c.start_date or c.start_date <= today) and (not c.end_date or c.end_date >= today)
    return render(request, "core/challenge_list.html", {"challenges": challenges})

def challenge_detail(request, pk):
    ch = get_object_or_404(Challenge, pk=pk)
    today = timezone.localdate()
    can_join_time = (not ch.start_date or ch.start_date <= today) and (not ch.end_date or ch.end_date >= today)

    already_joined = False
    if request.user.is_authenticated and getattr(request.user, "role", None) == "student":
        already_joined = Participation.objects.filter(challenge=ch, student=request.user).exists()

    parts = ch.participations.select_related("student").all()
    participant_names = [(p.student.full_name or p.student.username) for p in parts]

    return render(request, "core/challenge_detail.html", {
        "ch": ch,
        "can_join_time": can_join_time,
        "already_joined": already_joined,
        "participant_names": participant_names,
        "participations": parts
    })

# ---------- ساخت/ویرایش/حذف چالش ----------
@login_required
def create_challenge(request):
    if not (request.user.is_superuser or request.user.is_staff or request.user.role == "teacher"):
        messages.error(request, "دسترسی ایجاد چالش ندارید.")
        return redirect("home")

    if request.method == "POST":
        form = ChallengeForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.save()
            messages.success(request, "چالش با موفقیت ایجاد شد.")
            return redirect("core:challenge_detail", obj.id)
    else:
        form = ChallengeForm()
    return render(request, "core/challenge_form.html", {"form": form, "title": "ایجاد چالش جدید"})

@login_required
def edit_challenge(request, pk):
    ch = get_object_or_404(Challenge, pk=pk)
    if not (request.user.is_superuser or request.user.is_staff or request.user == ch.created_by):
        raise Http404()

    if request.method == "POST":
        form = ChallengeForm(request.POST, instance=ch)
        if form.is_valid():
            form.save()
            messages.success(request, "چالش ویرایش شد.")
            return redirect("core:challenge_detail", ch.id)
    else:
        # تبدیل تاریخ‌ها به شمسی برای نمایش بهتر (اختیاری؛ کاربر می‌تواند با شمسی بنویسد)
        form = ChallengeForm(instance=ch)
    return render(request, "core/challenge_form.html", {"form": form, "title": "ویرایش چالش"})

@login_required
def delete_challenge(request, pk):
    ch = get_object_or_404(Challenge, pk=pk)
    if not (request.user.is_superuser or request.user.is_staff or request.user == ch.created_by):
        raise Http404()

    if request.method == "POST":
        ch.delete()
        messages.success(request, "چالش حذف شد.")
        return redirect("core:challenge_list")
    return render(request, "core/confirm_delete.html", {"ch": ch})

# ---------- شرکت و ارسال ----------
@login_required
def join_challenge(request, challenge_id):
    ch = get_object_or_404(Challenge, pk=challenge_id)

    if getattr(request.user, "role", None) != "student":
        messages.error(request, "فقط دانشجو می‌تواند در چالش شرکت کند.")
        return redirect("core:challenge_detail", ch.id)

    today = timezone.localdate()
    if (ch.start_date and today < ch.start_date) or (ch.end_date and today > ch.end_date):
        messages.error(request, "خارج از بازهٔ زمانی چالش است.")
        return redirect("core:challenge_detail", ch.id)

    participation, created = Participation.objects.get_or_create(
        challenge=ch,
        student=request.user,          # ❗ مهم
        defaults={"status": "in_progress"},
    )
    return redirect("core:submit_progress", participation_id=participation.id)

@login_required
def submit_progress(request, participation_id):
    p = get_object_or_404(Participation, pk=participation_id)
    if p.student_id != request.user.id:
        raise Http404()

    if request.method == "POST":
        form = ParticipationSubmitForm(request.POST, request.FILES, instance=p)
        if form.is_valid():
            form.save()
            messages.success(request, "ارسال شما ذخیره شد.")
            return redirect("core:challenge_detail", p.challenge_id)
    else:
        form = ParticipationSubmitForm(instance=p)

    return render(request, "core/participation_submit.html", {"p": p, "form": form})

# ---------- ثبت‌نام و پروفایل ----------
def signup(request):
    if request.method == "POST":
        form = SignUpForm(request.POST)
        if form.is_valid():
            user = form.save()
            messages.success(request, "ثبت‌نام انجام شد و وارد شدید.")
            login(request, user)
            return redirect("home")
    else:
        form = SignUpForm()
    return render(request, "registration/signup.html", {"form": form})

@login_required
def profile(request):
    # اگر ادمین/استاد باشد، نقش هم قابل ویرایش است
    FormClass = AdminProfileForm if (request.user.is_staff or request.user.is_superuser) else ProfileForm

    if request.method == "POST":
        form_type = request.POST.get("form_type", "profile")

        if form_type == "profile":
            form = FormClass(request.POST, instance=request.user)
            pass_form = PasswordChangeForm(user=request.user)
            if form.is_valid():
                form.save()
                messages.success(request, "اطلاعات پروفایل ذخیره شد.")
                return redirect("profile")

        elif form_type == "password":
            form = FormClass(instance=request.user)
            pass_form = PasswordChangeForm(user=request.user, data=request.POST)
            if pass_form.is_valid():
                user = pass_form.save()
                update_session_auth_hash(request, user)  # لاگین باقی بماند
                messages.success(request, "رمز عبور با موفقیت تغییر کرد.")
                return redirect("profile")
    else:
        form = FormClass(instance=request.user)
        pass_form = PasswordChangeForm(user=request.user)

    return render(request, "core/profile.html", {"form": form, "pass_form": pass_form})

class _ParticipationEvaluateForm(forms.ModelForm):
    class Meta:
        model = Participation
        fields = ['status', 'grade', 'feedback']

@login_required
def evaluate_participation(request, participation_id):
    p = get_object_or_404(Participation, pk=participation_id)

    # اجازه: ادمین/استاد یا سازنده چالش
    if not (request.user.is_superuser or request.user.is_staff or p.challenge.created_by_id == request.user.id):
        messages.error(request, "شما به این بخش دسترسی ندارید.")
        return redirect('core:challenge_detail', p.challenge_id)


    if request.method == "POST":
        form = _ParticipationEvaluateForm(request.POST, instance=p)
        if form.is_valid():
            form.save()
            messages.success(request, "ارزیابی با موفقیت ثبت شد.")
            return redirect('core:challenge_detail', p.challenge_id)
    else:
        form = _ParticipationEvaluateForm(instance=p)

    return render(request, 'core/participation_evaluate.html', {'p': p, 'form': form})

@login_required
def dashboard_teacher(request):
    # فقط استاد/ادمین/استاف
    if not (request.user.is_superuser or request.user.is_staff or getattr(request.user, 'role', '') == 'teacher'):
        return redirect('dashboard_student')

    my_challenges = Challenge.objects.filter(created_by=request.user).order_by('-created_at')
    rows = [(ch, Participation.objects.filter(challenge=ch).select_related('student')) for ch in my_challenges]
    return render(request, 'core/dashboard_teacher.html', {'rows': rows})

@login_required
def dashboard_student(request):
    parts = (Participation.objects
             .select_related('challenge')
             .filter(student=request.user)
             .order_by('-submitted_at'))
    return render(request, 'core/dashboard_student.html', {'parts': parts})
