from app.db import SessionLocal
from app.seed import seed_defaults


if __name__ == '__main__':
    with SessionLocal() as session:
        seed_defaults(session)
    print('Seed data ready.')
