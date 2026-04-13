import random
from datetime import date, timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

User = get_user_model()


class Command(BaseCommand):
    help = "Seeds the database with realistic sample data"

    def handle(self, *args, **options):
        from accounts.models import CustomerProfile, NetworkOutage, ServicePlan
        from complaints.models import Complaint, ComplaintNote

        # Idempotent: skip if already seeded
        if User.objects.filter(username="admin1").exists():
            self.stdout.write(self.style.WARNING("Database already seeded. Skipping."))
            return

        self.stdout.write("Seeding database...")

        # --- Service Plans ---
        basic = ServicePlan.objects.create(
            name="Basic",
            data_allowance_gb=5,
            call_allowance_minutes=100,
            sms_allowance=200,
            monthly_cost=9.99,
            description="Entry-level plan for light users.",
        )
        standard = ServicePlan.objects.create(
            name="Standard",
            data_allowance_gb=20,
            call_allowance_minutes=500,
            sms_allowance=1000,
            monthly_cost=24.99,
            description="Our most popular plan for everyday use.",
        )
        premium = ServicePlan.objects.create(
            name="Premium",
            data_allowance_gb=100,
            call_allowance_minutes=2000,
            sms_allowance=5000,
            monthly_cost=49.99,
            description="Unlimited-feel plan for heavy users.",
        )
        self.stdout.write("  ✓ Service plans created")

        # --- Admin ---
        admin = User.objects.create_superuser(
            username="admin1",
            email="admin@example.com",
            password="Admin@1234",
            first_name="Diana",
            last_name="Prince",
            role="admin",
        )

        # --- Agents ---
        agent_data = [
            ("agent1", "Marcus", "Bell", "agent1@example.com"),
            ("agent2", "Sophie", "Turner", "agent2@example.com"),
            ("agent3", "James", "Okafor", "agent3@example.com"),
        ]
        agents = []
        for username, first, last, email in agent_data:
            a = User.objects.create_user(
                username=username,
                email=email,
                password="Agent@1234",
                first_name=first,
                last_name=last,
                role="agent",
            )
            agents.append(a)
        self.stdout.write("  ✓ Agent accounts created")

        # --- Customers ---
        customer_data = [
            (
                "customer1",
                "Alice",
                "Johnson",
                "alice@example.com",
                "ACC-10001",
                standard,
                45.50,
                12.3,
                210,
                85,
                "North District",
                date(2024, 3, 1),
                24.99,
            ),
            (
                "customer2",
                "Brian",
                "Kamau",
                "brian@example.com",
                "ACC-10002",
                basic,
                5.00,
                3.8,
                60,
                120,
                "East District",
                date(2024, 4, 1),
                9.99,
            ),
            (
                "customer3",
                "Carla",
                "Mendes",
                "carla@example.com",
                "ACC-10003",
                premium,
                120.00,
                55.2,
                890,
                430,
                "South District",
                date(2024, 3, 15),
                49.99,
            ),
            (
                "customer4",
                "David",
                "Singh",
                "david@example.com",
                "ACC-10004",
                standard,
                0.00,
                18.7,
                499,
                990,
                "West District",
                date(2024, 4, 5),
                24.99,
            ),
            (
                "customer5",
                "Elena",
                "Petrov",
                "elena@example.com",
                "ACC-10005",
                basic,
                22.75,
                4.1,
                88,
                175,
                "Central Zone",
                date(2024, 3, 28),
                9.99,
            ),
        ]
        customers = []
        for (
            username,
            first,
            last,
            email,
            ref,
            plan,
            balance,
            data_used,
            calls_used,
            sms_used,
            region,
            pay_date,
            pay_amt,
        ) in customer_data:
            u = User.objects.create_user(
                username=username,
                email=email,
                password="Customer@1234",
                first_name=first,
                last_name=last,
                role="customer",
                phone_number=f"+1-800-{random.randint(1000000, 9999999)}",
            )
            CustomerProfile.objects.create(
                user=u,
                account_reference=ref,
                plan=plan,
                account_balance=balance,
                data_used_gb=data_used,
                calls_used_minutes=calls_used,
                sms_used=sms_used,
                region=region,
                last_payment_date=pay_date,
                last_payment_amount=pay_amt,
            )
            customers.append(u)
        self.stdout.write("  ✓ Customer accounts created")

        # --- Network Outages ---
        NetworkOutage.objects.create(
            title="Mobile Data Disruption",
            description="Intermittent mobile data service affecting 4G/LTE connectivity. Engineers are actively working to restore full service.",
            affected_area="North District",
            status="active",
            started_at=timezone.now() - timedelta(hours=6),
        )
        NetworkOutage.objects.create(
            title="Voice Call Degradation",
            description="Some customers in the East District may experience dropped calls or reduced voice quality due to a faulty base station. Estimated resolution within 4 hours.",
            affected_area="East District",
            status="active",
            started_at=timezone.now() - timedelta(hours=2),
        )
        NetworkOutage.objects.create(
            title="SMS Gateway Maintenance",
            description="Planned maintenance on SMS gateway completed. Service fully restored.",
            affected_area="All Regions",
            status="resolved",
            started_at=timezone.now() - timedelta(days=2),
            resolved_at=timezone.now() - timedelta(days=1, hours=18),
        )
        self.stdout.write("  ✓ Network outages created")

        # --- Complaints ---
        complaint_scenarios = [
            # (customer_idx, category, description, status, agent_idx, resolution_notes, days_ago)
            (
                0,
                "billing",
                "I was charged twice for my monthly plan this billing cycle. Please investigate and refund the duplicate charge.",
                "resolved",
                0,
                "Duplicate charge confirmed and refunded to customer account.",
                10,
            ),
            (
                0,
                "network",
                "My 4G data connection has been extremely slow for the past week. Speeds are below 1 Mbps consistently.",
                "in_progress",
                1,
                "",
                3,
            ),
            (
                1,
                "billing",
                "I received an unexpected roaming charge on my bill despite not travelling abroad this month.",
                "open",
                None,
                "",
                1,
            ),
            (
                1,
                "device",
                "My SIM card keeps getting ejected from my handset and I am unable to make calls.",
                "closed",
                0,
                "Customer replaced SIM card. Issue resolved.",
                15,
            ),
            (
                2,
                "roaming",
                'International roaming is not working in Portugal. I am getting "No Service" even though my plan includes EU roaming.',
                "escalated",
                2,
                "",
                6,
            ),
            (
                2,
                "network",
                "Complete loss of signal in my home address for the past 3 days. This is seriously affecting my work.",
                "in_progress",
                1,
                "Network team investigating mast issue in South District.",
                4,
            ),
            (
                2,
                "billing",
                "My data top-up was deducted but the data was never added to my account.",
                "resolved",
                0,
                "Top-up manually applied. Issue was a processing delay.",
                8,
            ),
            (
                3,
                "network",
                "Calls keep dropping after approximately 2 minutes. This has been happening consistently for 5 days.",
                "open",
                None,
                "",
                2,
            ),
            (
                3,
                "billing",
                "I was not informed about a price increase for my Standard plan. I demand an explanation and a refund of the difference.",
                "escalated",
                2,
                "Escalated per customer request. Awaiting manager review.",
                7,
            ),
            (
                3,
                "other",
                "I would like to upgrade my plan but the self-service portal is not showing the Premium option for my account.",
                "in_progress",
                1,
                "",
                1,
            ),
            (
                4,
                "billing",
                "My auto-pay failed this month but I was not notified. Now I have a late fee on my account.",
                "open",
                None,
                "",
                0,
            ),
            (
                4,
                "network",
                "No mobile data available at all since yesterday afternoon. I have restarted my phone multiple times.",
                "resolved",
                2,
                "Issue linked to North District outage. Service restored automatically.",
                3,
            ),
            (
                4,
                "device",
                "My voicemail is not recording messages. Callers say it rings out instead of reaching voicemail.",
                "in_progress",
                0,
                "Voicemail service reset. Customer testing.",
                2,
            ),
            (
                0,
                "roaming",
                "Data roaming charges appeared on my bill for a trip last month but I had data roaming turned off on my device.",
                "open",
                None,
                "",
                0,
            ),
            (
                1,
                "other",
                "I cannot access my online account portal. Password reset emails are not arriving even after multiple attempts.",
                "closed",
                1,
                "Account portal access restored. Email filtering was blocking reset emails.",
                20,
            ),
        ]

        for (
            cust_idx,
            cat,
            desc,
            status,
            agent_idx,
            res_notes,
            days_ago,
        ) in complaint_scenarios:
            created_time = timezone.now() - timedelta(
                days=days_ago, hours=random.randint(0, 12)
            )
            resolved_at = None
            if status in ["resolved", "closed"]:
                resolved_at = created_time + timedelta(days=random.randint(1, 5))

            c = Complaint(
                customer=customers[cust_idx],
                category=cat,
                description=desc,
                status=status,
                assigned_agent=agents[agent_idx] if agent_idx is not None else None,
                resolution_notes=res_notes,
                created_at=created_time,
                resolved_at=resolved_at,
            )
            # Bypass auto_now_add
            c.save()
            Complaint.objects.filter(pk=c.pk).update(created_at=created_time)

            if status == "escalated":
                c.escalation_reason = "Issue unresolved after initial investigation. Customer requesting senior review."
                Complaint.objects.filter(pk=c.pk).update(
                    escalation_reason=c.escalation_reason
                )

            # Add some notes
            if agent_idx is not None:
                ComplaintNote.objects.create(
                    complaint=c,
                    author=agents[agent_idx],
                    content=f"Complaint received and reviewed. Category confirmed as {cat}. Initial investigation started.",
                )
                if status in ["in_progress", "resolved", "closed", "escalated"]:
                    ComplaintNote.objects.create(
                        complaint=c,
                        author=agents[agent_idx],
                        content="Customer contacted for additional details. Awaiting response.",
                    )

        self.stdout.write("  ✓ Complaints and notes created")
        self.stdout.write(self.style.SUCCESS("\n✅ Database seeded successfully!"))
        self.stdout.write("\nLogin credentials:")
        self.stdout.write("  Admin:     admin1 / Admin@1234")
        self.stdout.write("  Agents:    agent1, agent2, agent3 / Agent@1234")
        self.stdout.write("  Customers: customer1–customer5 / Customer@1234")
