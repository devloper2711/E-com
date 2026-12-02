import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from accounts.models import CustomerProfile


class Command(BaseCommand):
    help = 'Provision the initial Super Admin account from environment variables with forced temporary password change on first login.'

    def add_arguments(self, parser):
        parser.add_argument('--force-reset', action='store_true', help='Reset password and mark must_change_password=True if admin already exists')

    def handle(self, *args, **options):
        username = os.environ.get('INITIAL_ADMIN_USERNAME', 'admin')
        email = os.environ.get('INITIAL_ADMIN_EMAIL', 'admin@techbazaar.in')
        temp_password = os.environ.get('INITIAL_ADMIN_PASSWORD', 'admin@123')

        user, created = User.objects.get_or_create(
            username=username,
            defaults={
                'email': email,
                'is_staff': True,
                'is_superuser': True,
                'first_name': 'Super',
                'last_name': 'Admin',
            }
        )

        if created:
            user.set_password(temp_password)
            user.save()
            CustomerProfile.objects.update_or_create(
                user=user,
                defaults={
                    'role': 'super_admin',
                    'is_profile_complete': True,
                    'must_change_password': True,
                }
            )
            self.stdout.write(self.style.SUCCESS(
                f"Initial Super Admin '{username}' provisioned. Temporary password change will be enforced on first login."
            ))
        else:
            profile, _ = CustomerProfile.objects.get_or_create(user=user)
            profile.role = 'super_admin'
            if options['force_reset']:
                user.set_password(temp_password)
                user.is_staff = True
                user.is_superuser = True
                user.save()
                profile.must_change_password = True
                self.stdout.write(self.style.SUCCESS(
                    f"Super Admin '{username}' password reset to environment temporary password with forced change on next login."
                ))
            else:
                self.stdout.write(self.style.WARNING(
                    f"Super Admin '{username}' already exists. Use --force-reset to re-apply temporary password."
                ))
            profile.save()
