from django.contrib import admin

from apps.aid.models import AidCommitment, AidRequest


@admin.register(AidRequest)
class AidRequestAdmin(admin.ModelAdmin):
    list_display = (
        "title", "context_type", "status", "geographic_scope",
        "creator_did", "created_at",
    )
    list_filter = ("status", "context_type", "geographic_scope")
    search_fields = ("title", "description", "creator_did")
    readonly_fields = ("id", "created_at", "updated_at")


@admin.register(AidCommitment)
class AidCommitmentAdmin(admin.ModelAdmin):
    list_display = ("request", "fulfillment_did", "activated_at")
    list_filter = ("request__status",)
    search_fields = ("fulfillment_did", "chat_room_jid")
    readonly_fields = ("commitment_id", "activated_at")
