import sys
import importlib.util
import pprint

print('cwd:', sys.path[0])
print('\nsys.path:')
pprint.pprint(sys.path)

for name in ['users', 'users.migrations', 'users.migrations.0002_alter_userregistrationmodel_email_and_more']:
    spec = importlib.util.find_spec(name)
    print('\nfind_spec(%r) ->' % name, spec)

try:
    import users
    print('\nusers.__file__ ->', users.__file__)
except Exception as e:
    print('\nimport users failed:')
    raise
