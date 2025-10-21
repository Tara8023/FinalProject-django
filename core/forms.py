from django import forms
from django.contrib.auth.forms import UserCreationForm, PasswordChangeForm
from .models import CustomUser, Participation, Challenge
import jdatetime, re
from datetime import date
from .utils import parse_jalali_date


# --- اعداد فارسی → انگلیسی ---
_FA_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
_EN_DIGITS = "0123456789"
_TRANS = str.maketrans(_FA_DIGITS, _EN_DIGITS)

def fa_to_en(s: str) -> str:
    return s.translate(_TRANS)

def parse_jalali_date(s: str) -> date:
    s = fa_to_en(s.strip())
    y, m, d = [int(x) for x in re.split(r"[/-]", s)]
    return jdatetime.date(y, m, d).togregorian()

# --- فرم چالش (با ورودی تاریخ شمسی) ---
class ChallengeForm(forms.ModelForm):
    class Meta:
        model = Challenge
        fields = ["title", "description", "category", "start_date", "end_date"]
        widgets = {
            "title": forms.TextInput(attrs={"placeholder": "عنوان چالش"}),
            "description": forms.Textarea(attrs={"rows": 5, "placeholder": "توضیحات"}),
            "category": forms.TextInput(attrs={"placeholder": "مثلاً: هوش مصنوعی"}),
            "start_date": forms.TextInput(attrs={"placeholder": "مثال: 1404/07/25"}),
            "end_date": forms.TextInput(attrs={"placeholder": "مثال: 1404/08/01"}),
        }

    def clean_start_date(self):
        v = self.cleaned_data.get("start_date")
        if isinstance(v, str) and "/" in v:
            return parse_jalali_date(v)
        return v

    def clean_end_date(self):
        v = self.cleaned_data.get("end_date")
        if isinstance(v, str) and "/" in v:
            return parse_jalali_date(v)
        return v

# --- فرم ارسال مشارکت ---
class ParticipationSubmitForm(forms.ModelForm):
    class Meta:
        model = Participation
        fields = ["progress_report", "submission_file"]
        widgets = {
            "progress_report": forms.Textarea(attrs={"rows": 5, "placeholder": "توضیحات/گزارش شما"}),
        }

# --- فرم ثبت‌نام ---
class SignUpForm(UserCreationForm):
    class Meta:
        model = CustomUser
        fields = ("username", "full_name", "role", "password1", "password2")

# --- فرم‌های پروفایل ---
class ProfileForm(forms.ModelForm):
    """فرم ویرایش پروفایل برای کاربران عادی (بدون نقش)"""
    class Meta:
        model = CustomUser
        fields = ("username", "full_name", "email")
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "نام کاربری"}),
            "full_name": forms.TextInput(attrs={"placeholder": "نام و نام‌خانوادگی"}),
            "email": forms.EmailInput(attrs={"placeholder": "ایمیل"}),
        }

class AdminProfileForm(ProfileForm):
    """فرم ویرایش پروفایل برای ادمین/استاد (با امکان تغییر نقش)"""
    class Meta(ProfileForm.Meta):
        fields = ("username", "full_name", "email", "role")

