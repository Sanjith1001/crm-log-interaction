import uuid
from sqlalchemy import select, or_
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.hcp import Hcp
from app.models.prescription_preference import PrescriptionPreference
from app.models.product import Product
from app.schemas.hcp import HcpCreate


async def _resolve_preferred_product_id(
    db: AsyncSession, brand_preference: str | None
) -> uuid.UUID | None:
    if not brand_preference or brand_preference.strip().lower() in {"", "none"}:
        return None
    res = await db.execute(
        select(Product).where(Product.name.ilike(f"%{brand_preference.strip()}%"))
    )
    product = res.scalar_one_or_none()
    return product.id if product else None


async def get_hcp_by_id(db: AsyncSession, hcp_id: uuid.UUID) -> Hcp | None:
    stmt = (
        select(Hcp)
        .options(selectinload(Hcp.prescription_preference_record))
        .where(Hcp.id == hcp_id)
    )
    result = await db.execute(stmt)
    return result.scalar_one_or_none()


async def search_hcps(db: AsyncSession, query: str | None = None) -> list[Hcp]:
    stmt = select(Hcp).options(selectinload(Hcp.prescription_preference_record))
    if query:
        clean_query = query.strip()
        # Clean common doctor prefixes for fuzzy search
        for prefix in ["dr.", "dr ", "doctor.", "doctor "]:
            if clean_query.lower().startswith(prefix):
                clean_query = clean_query[len(prefix):].strip()

        stmt = stmt.where(
            or_(
                Hcp.name.ilike(f"%{clean_query}%"),
                Hcp.specialty.ilike(f"%{query}%"),
                Hcp.hospital.ilike(f"%{query}%"),
                Hcp.city.ilike(f"%{query}%"),
            )
        )
    result = await db.execute(stmt)
    return list(result.scalars().all())


async def create_hcp(db: AsyncSession, hcp_in: HcpCreate) -> Hcp:
    hcp_data = hcp_in.model_dump(exclude={"prescription_preferences"}, exclude_none=True)
    hcp = Hcp(**hcp_data)
    db.add(hcp)
    await db.flush()

    prefs = hcp_in.prescription_preferences or {}
    if prefs:
        brand_pref = prefs.get("brand_preference")
        preferred_product_id = await _resolve_preferred_product_id(db, brand_pref)
        db.add(
            PrescriptionPreference(
                hcp_id=hcp.id,
                preferred_product_id=preferred_product_id,
                brand_preference=brand_pref,
                patient_volume=prefs.get("patient_volume"),
                notes=prefs.get("notes"),
            )
        )

    await db.commit()
    return await get_hcp_by_id(db, hcp.id) or hcp


async def upsert_prescription_preference(
    db: AsyncSession,
    hcp_id: uuid.UUID,
    brand_preference: str | None = None,
    patient_volume: str | None = None,
    notes: str | None = None,
) -> PrescriptionPreference | None:
    hcp = await get_hcp_by_id(db, hcp_id)
    if not hcp:
        return None

    preferred_product_id = await _resolve_preferred_product_id(db, brand_preference)
    pref = hcp.prescription_preference_record
    if pref:
        pref.brand_preference = brand_preference
        pref.preferred_product_id = preferred_product_id
        pref.patient_volume = patient_volume
        pref.notes = notes
    else:
        pref = PrescriptionPreference(
            hcp_id=hcp.id,
            preferred_product_id=preferred_product_id,
            brand_preference=brand_preference,
            patient_volume=patient_volume,
            notes=notes,
        )
        db.add(pref)

    await db.commit()
    await db.refresh(pref)
    return pref
