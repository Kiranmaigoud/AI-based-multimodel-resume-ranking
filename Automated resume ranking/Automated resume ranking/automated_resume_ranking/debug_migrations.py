import pkgutil
import users
import users.migrations as m

print('users package:', users.__file__)
print('migrations pkg:', m.__file__)
print('modules:', [name for _, name, _ in pkgutil.iter_modules(m.__path__)])
