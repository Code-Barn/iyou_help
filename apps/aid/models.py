import uuid

from django.db import models


class AidRequest(models.Model):
    """Mutual aid request — COMS/POMS.

    Structurally incapable of custodial asset ownership. No payment IDs,
    currency tokens, account credits, platform cuts, or transaction values
    exist at any layer.
    """

    class ContextType(models.TextChoices):
        LABOR = "LABOR", "Labor"
        EQUIPMENT = "EQUIPMENT", "Equipment"
        COORDINATION = "COORDINATION", "Coordination"
        REUSE_POOL = "REUSE_POOL", "Reuse Pool"

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CLAIMED = "CLAIMED", "Claimed"
        RESOLVED = "RESOLVED", "Resolved"

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    creator_did = models.CharField(max_length=512, db_index=True)
    context_type = models.CharField(
        max_length=16,
        choices=ContextType.choices,
        default=ContextType.LABOR,
    )
    title = models.CharField(max_length=256)
    description = models.TextField(blank=True, default="")
    geohash_anchor = models.CharField(max_length=12, blank=True, default="")
    geographic_scope = models.CharField(max_length=64, db_index=True)
    status = models.CharField(
        max_length=16,
        choices=Status.choices,
        default=Status.OPEN,
        db_index=True,
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"[{self.status}] {self.title} — {self.geographic_scope}"

    def to_nostr_payload(self):
        """Serialize to unsigned Nostr Event structure (Kind 30024).

        Returns a dict matching the Nostr event envelope, ready for
        frontend handoff to the port 9001 signing pipeline.
        """
        return {
            "kind": 30024,
            "tags": [
                ["d", str(self.id)],
                ["title", self.title],
                ["context_type", self.context_type],
                ["geohash", self.geohash_anchor or ""],
                ["geographic_scope", self.geographic_scope],
                ["status", self.status],
                ["creator_did", self.creator_did],
                ["created_at", str(int(self.created_at.timestamp()))],
            ],
            "content": self.description,
            "created_at": int(self.created_at.timestamp()),
        }


class AidCommitment(models.Model):
    """Peer commitment to fulfill an AidRequest — POMS model.

    Tracks the Converse.js XMPP chat room handle for decentralized
    coordination. No financial instrument fields exist.
    """

    commitment_id = models.UUIDField(
        primary_key=True, default=uuid.uuid4, editable=False
    )
    request = models.ForeignKey(
        AidRequest,
        on_delete=models.CASCADE,
        related_name="commitments",
    )
    fulfillment_did = models.CharField(max_length=512, db_index=True)
    activated_at = models.DateTimeField(auto_now_add=True)
    chat_room_jid = models.CharField(
        max_length=256, blank=True, default=""
    )

    class Meta:
        ordering = ["-activated_at"]

    def __str__(self):
        return f"Commitment by {self.fulfillment_did} on {self.request}"
