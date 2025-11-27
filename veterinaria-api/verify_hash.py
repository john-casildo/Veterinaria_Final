from passlib.context import CryptContext

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
hash_str = "$2b$12$gzuOzLN7UQsAGNVlSo.uO.hdmPYFs0P2Fha6HxaU63mevo9fnQNIa"

# Try common passwords used in seeding
candidates = ["password123", "admin", "secret", "123456"]

found = False
for p in candidates:
    if pwd_context.verify(p, hash_str):
        print(f"The hash matches the password: '{p}'")
        found = True
        break

if not found:
    print("Could not match against common passwords.")
