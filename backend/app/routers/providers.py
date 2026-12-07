from fastapi import APIRouter

from app.providers.registry import registry
from app.schemas.system import ProviderInfo, ProviderStatusResponse

router = APIRouter(tags=["providers"])


@router.get("/api/providers/status", response_model=ProviderStatusResponse)
def get_provider_status():
    statuses = registry.get_all_statuses()
    providers = [
        ProviderInfo(
            name=s["name"],
            status=s["status"],
            description=s["description"],
        )
        for s in statuses
    ]
    return ProviderStatusResponse(providers=providers)
