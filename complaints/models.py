from django.db import models
from django.utils import timezone


class Complaint(models.Model):
    STATUS_OPEN = "open"
    STATUS_IN_PROGRESS = "in_progress"
    STATUS_ESCALATED = "escalated"
    STATUS_RESOLVED = "resolved"
    STATUS_CLOSED = "closed"
    STATUS_CHOICES = [
        (STATUS_OPEN, "Open"),
        (STATUS_IN_PROGRESS, "In Progress"),
        (STATUS_ESCALATED, "Escalated"),
        (STATUS_RESOLVED, "Resolved"),
        (STATUS_CLOSED, "Closed"),
    ]

    CATEGORY_BILLING = "billing"
    CATEGORY_NETWORK = "network"
    CATEGORY_DEVICE = "device"
    CATEGORY_ROAMING = "roaming"
    CATEGORY_OTHER = "other"
    CATEGORY_CHOICES = [
        (CATEGORY_BILLING, "Billing"),
        (CATEGORY_NETWORK, "Network"),
        (CATEGORY_DEVICE, "Device"),
        (CATEGORY_ROAMING, "Roaming"),
        (CATEGORY_OTHER, "Other"),
    ]

    customer = models.ForeignKey(
        "accounts.User",
        on_delete=models.CASCADE,
        related_name="complaints",
        limit_choices_to={"role": "customer"},
    )
    account_reference = models.CharField(max_length=20, blank=True)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField()
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default=STATUS_OPEN
    )
    assigned_agent = models.ForeignKey(
        "accounts.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="assigned_complaints",
        limit_choices_to={"role": "agent"},
    )
    escalation_reason = models.TextField(blank=True)
    resolution_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    resolved_at = models.DateTimeField(null=True, blank=True)

    STATUS_ORDER = [
        STATUS_OPEN,
        STATUS_IN_PROGRESS,
        STATUS_ESCALATED,
        STATUS_RESOLVED,
        STATUS_CLOSED,
    ]

    def save(self, *args, **kwargs):
        # Auto-populate account reference
        if not self.account_reference and self.customer_id:
            try:
                self.account_reference = self.customer.profile.account_reference
            except Exception:
                pass
        # Track resolved timestamp
        if (
            self.status in [self.STATUS_RESOLVED, self.STATUS_CLOSED]
            and not self.resolved_at
        ):
            self.resolved_at = timezone.now()
        super().save(*args, **kwargs)

    def get_status_display_class(self):
        return {
            "open": "warning",
            "in_progress": "info",
            "escalated": "danger",
            "resolved": "success",
            "closed": "secondary",
        }.get(self.status, "light")

    def age_days(self):
        return (timezone.now() - self.created_at).days

    def __str__(self):
        return f"#{self.pk} {self.category} - {self.customer} ({self.status})"


class ComplaintNote(models.Model):
    complaint = models.ForeignKey(
        Complaint, on_delete=models.CASCADE, related_name="notes"
    )
    author = models.ForeignKey("accounts.User", on_delete=models.CASCADE)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["created_at"]

    def __str__(self):
        return f"Note on #{self.complaint.pk} by {self.author}"
