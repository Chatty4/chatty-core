from asgiref.sync import async_to_sync
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin

from users.models import User
from users.services import UserService


@admin.register(User)
class UserAdmin(BaseUserAdmin):
    ordering = ["email"]
    list_display = ["email", "display_name", "is_active", "is_staff", "date_joined"]
    list_filter = ["is_active", "is_staff"]
    search_fields = ["email", "display_name"]
    fieldsets = (
        (None, {"fields": ("email", "password")}),
        ("Profile", {"fields": ("display_name", "avatar", "timezone")}),
        ("Permissions", {"fields": ("is_active", "is_staff")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "display_name", "password1", "password2"),
            },
        ),
    )
    filter_horizontal = ()
    raw_id_fields = ["avatar"]  # a plain id box, not a dropdown of every file

    # deactivation only through the action below, so the user.deactivated event,
    # token revocation and team hand-off are never skipped

    readonly_fields = ["is_active"]
    actions = ["deactivate"]

    def has_delete_permission(self, request, obj=None):
        return False  # deletes cascade through memberships; use the deactivate action

    @admin.action(description="Deactivate selected users")
    def deactivate(self, request, queryset):
        user_ids = list(queryset.values_list("id", flat=True))
        deactivated = async_to_sync(UserService.deactivate)(user_ids)
        self.message_user(request, f"Deactivated {len(deactivated)} user(s).", messages.SUCCESS)
