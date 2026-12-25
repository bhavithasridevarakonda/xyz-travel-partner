from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from django.contrib.auth.forms import AdminUserCreationForm, UserChangeForm

from .models import StudentRecord, User
from .services import suspend_user


class NewUserForm(AdminUserCreationForm):
    class Meta:
        model = User
        fields = ("email", "full_name", "roll_number", "phone", "gender")


class EditUserForm(UserChangeForm):
    class Meta:
        model = User
        fields = "__all__"


@admin.register(User)
class StudentUserAdmin(UserAdmin):
    add_form = NewUserForm
    form = EditUserForm
    list_display = ("roll_number", "full_name", "email", "gender", "is_verified", "is_active")
    list_filter = ("is_verified", "is_active", "gender")
    search_fields = ("roll_number", "full_name", "email")
    ordering = ("roll_number",)
    readonly_fields = ("is_active", "last_login")
    actions = ["verify_users", "suspend_users", "reactivate_users"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Student", {"fields": ("full_name", "roll_number", "phone", "gender")}),
        ("Access", {"fields": ("is_verified", "is_active", "is_staff", "is_superuser", "groups", "user_permissions")}),
        ("History", {"fields": ("last_login",)}),
    )
    add_fieldsets = (
        (None, {"fields": ("email", "full_name", "roll_number", "phone", "gender",
                           "usable_password", "password1", "password2")}),
    )

    @admin.action(description="Verify selected users", permissions=["change"])
    def verify_users(self, request, queryset):
        count = queryset.update(is_verified=True)
        self.message_user(request, f"{count} user(s) verified.")

    @admin.action(description="Suspend selected users", permissions=["change"])
    def suspend_users(self, request, queryset):
        users = queryset.filter(is_active=True, is_staff=False)
        count = 0
        for user in users:
            suspend_user(user)
            count += 1
        self.message_user(request, f"{count} user(s) suspended. Staff accounts are skipped.")

    @admin.action(description="Reactivate selected users", permissions=["change"])
    def reactivate_users(self, request, queryset):
        count = queryset.update(is_active=True)
        self.message_user(request, f"{count} user(s) reactivated.")


@admin.register(StudentRecord)
class StudentRecordAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "full_name", "email", "gender")
    search_fields = ("roll_number", "full_name", "email")