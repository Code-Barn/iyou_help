from django.contrib import admin
from django.contrib.auth.models import User

admin.site.unregister(User)


@admin.register(User)
class ZeroCustodyUserAdmin(admin.ModelAdmin):
    """Restricted User admin — no custodial fields permitted."""
    list_display = ("username", "email", "is_active", "date_joined")
    search_fields = ("username", "email")
    readonly_fields = ("date_joined",)
