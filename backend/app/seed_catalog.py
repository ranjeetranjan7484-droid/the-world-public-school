import json
from pathlib import Path

from sqlalchemy import create_engine
from sqlalchemy.orm import Session

from app.config import get_settings
from app.models import Service, ServiceCategory


def main() -> None:
    settings = get_settings()
    if not settings.database_url:
        raise RuntimeError("DATABASE_URL is required.")
    catalog = json.loads(Path(__file__).with_name("catalog_seed.json").read_text(encoding="utf-8"))
    engine = create_engine(settings.database_url, pool_pre_ping=True)
    with Session(engine) as session, session.begin():
        for index, category in enumerate(catalog["categories"]):
            if session.get(ServiceCategory, category["id"]) is None:
                session.add(
                    ServiceCategory(
                        id=category["id"],
                        name=category["name"],
                        icon=category["icon"],
                        sort_order=index,
                        is_active=True,
                    )
                )
        session.flush()
        for index, service in enumerate(catalog["services"]):
            if session.get(Service, service["id"]) is None:
                session.add(
                    Service(
                        id=service["id"],
                        category_id=service["category_id"],
                        name=service["name"],
                        icon=service["icon"],
                        description=service["description"],
                        pricing_model="quote",
                        starting_price_paise=None,
                        sort_order=index,
                        is_active=True,
                    )
                )
    engine.dispose()


if __name__ == "__main__":
    main()
