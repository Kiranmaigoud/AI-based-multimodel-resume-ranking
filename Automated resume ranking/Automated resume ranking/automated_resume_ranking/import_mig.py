import importlib
try:
    m = importlib.import_module('users.migrations.0002_alter_userregistrationmodel_email_and_more')
    print('imported:', m.__file__)
except Exception as e:
    import traceback
    traceback.print_exc()
