"""Run with: python -m scripts.seed  (from the backend/ directory)."""
from app.core.database import SessionLocal
from app.seed import ADMIN_EMAIL, ADMIN_PASSWORD, DEMO_USER_EMAIL, DEMO_USER_PASSWORD, seed

if __name__ == "__main__":
    with SessionLocal() as session:
        seed(session)
    print("Seeded demo data.")
    print(f"  admin: {ADMIN_EMAIL} / {ADMIN_PASSWORD}")
    print(f"  user:  {DEMO_USER_EMAIL} / {DEMO_USER_PASSWORD}")
