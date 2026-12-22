"""Which NSE indices each stock belongs to."""

from fastapi import APIRouter

from steady.api.schemas import IndexOut, MemberOut
from steady.constants import INDEXES_PATH
from steady.services.indices import IndexService


def indices_router(service: IndexService) -> APIRouter:
    router = APIRouter(prefix=INDEXES_PATH, tags=["indices"])

    @router.get("")
    def indices() -> list[IndexOut]:
        """Every NSE index the app tracks, with its members and when the list was fetched."""
        return [
            IndexOut(
                name=i.name,
                group=i.group,
                fetched_at=i.fetched_at,
                members=[
                    MemberOut(
                        symbol=m.symbol,
                        company=m.company,
                        industry=m.industry,
                        isin=m.isin,
                        lot=m.lot,
                    )
                    for m in i.members
                ],
            )
            for i in service.lists()
        ]

    return router
