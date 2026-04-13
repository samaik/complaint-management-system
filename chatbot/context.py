from django.utils import timezone

from accounts.models import NetworkOutage
from complaints.models import Complaint


def build_customer_context(user):
    """
    Builds a structured text context of the customer's account data
    to pass to the LLM. Only includes data relevant to the logged-in user.
    """
    lines = []

    lines.append(f"Customer Name: {user.get_full_name() or user.username}")
    lines.append(f"Username: {user.username}")

    try:
        profile = user.profile
        lines.append(f"Account Reference: {profile.account_reference}")
        lines.append(f"Region: {profile.region or 'Not specified'}")
        lines.append(f"Account Balance: ${profile.account_balance:.2f}")
        lines.append(
            f"Join Date: {profile.join_date.strftime('%d %B %Y') if profile.join_date else 'N/A'}"
        )

        if profile.last_payment_date:
            lines.append(
                f"Last Payment Date: {profile.last_payment_date.strftime('%d %B %Y')}"
            )
            lines.append(f"Last Payment Amount: ${profile.last_payment_amount:.2f}")
        else:
            lines.append("Last Payment: No payment on record")

        if profile.plan:
            plan = profile.plan
            lines.append(f"\n--- Current Service Plan ---")
            lines.append(f"Plan Name: {plan.name}")
            lines.append(f"Monthly Cost: ${plan.monthly_cost:.2f}")
            lines.append(f"Data Allowance: {plan.data_allowance_gb} GB")
            lines.append(f"Call Allowance: {plan.call_allowance_minutes} minutes")
            lines.append(f"SMS Allowance: {plan.sms_allowance} SMS")

            lines.append(f"\n--- Current Month Usage ---")
            lines.append(
                f"Data Used: {profile.data_used_gb} GB of {plan.data_allowance_gb} GB"
            )
            data_remaining = float(plan.data_allowance_gb) - float(profile.data_used_gb)
            lines.append(f"Data Remaining: {max(data_remaining, 0):.2f} GB")
            lines.append(
                f"Calls Used: {profile.calls_used_minutes} minutes of {plan.call_allowance_minutes} minutes"
            )
            lines.append(f"SMS Used: {profile.sms_used} of {plan.sms_allowance}")
        else:
            lines.append("Current Plan: No active plan")

    except Exception:
        lines.append("Account profile: Not available")

    # Complaints
    complaints = Complaint.objects.filter(customer=user).order_by("-created_at")[:10]
    lines.append(f"\n--- Complaints ({complaints.count()} recent) ---")
    if complaints.exists():
        for c in complaints:
            lines.append(
                f"  Complaint #{c.pk}: Category={c.get_category_display()}, "
                f"Status={c.get_status_display()}, "
                f"Submitted={c.created_at.strftime('%d %b %Y')}"
            )
    else:
        lines.append("  No complaints on record.")

    # Active network outages
    outages = NetworkOutage.objects.filter(status="active")
    lines.append(f"\n--- Active Network Outages ---")
    if outages.exists():
        for o in outages:
            lines.append(
                f"  Outage: {o.title} | Area: {o.affected_area} | Since: {o.started_at.strftime('%d %b %Y %H:%M')}"
            )
            lines.append(f"  Details: {o.description}")
    else:
        lines.append("  No active network outages at this time.")

    return "\n".join(lines)
