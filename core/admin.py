from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth import get_user_model
from .models import CustomUser
from .models import Challenge
from .models import Participation

User = get_user_model()

@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ('اطلاعات نقش', {'fields': ('role',)}),
    )
    list_display = ('username', 'email', 'first_name', 'last_name', 'role', 'is_staff')
    list_filter = ('role',)



@admin.register(Challenge)
class ChallengeAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_by', 'start_date', 'end_date')

    def has_add_permission(self, request):
        return request.user.role == 'teacher' or request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.role == 'teacher' or request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.role == 'teacher' or request.user.is_superuser



@admin.register(Participation)
class ParticipationAdmin(admin.ModelAdmin):
    list_display = ('student', 'challenge', 'status', 'submitted_at')

    def has_add_permission(self, request):
        return request.user.role == 'student' or request.user.is_superuser

    def has_change_permission(self, request, obj=None):
        return request.user.role == 'student' or request.user.is_superuser

    def has_delete_permission(self, request, obj=None):
        return request.user.role == 'student' or request.user.is_superuser
