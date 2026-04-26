import os
import sys
import traceback

cwd = os.getcwd()
sys.path.insert(0, cwd)
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'automated_resume_ranking.settings')

try:
    import django
    django.setup()
    import users
    print('users package:', users.__file__)
    from django.core.management import call_command
    print('\nShowing migrations for app `users`:\n')
    call_command('showmigrations', 'users')
    print('\nApplying migrations:\n')
    call_command('migrate', '--noinput')
    print('\nMigrations applied successfully')
except Exception:
    traceback.print_exc()
    sys.exit(1)
