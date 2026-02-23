from fastapi import APIRouter, Depends, HTTPException
import httpx
from pydantic.networks import EmailStr

from app.api.deps import get_current_active_superuser
from app.models import Message
from app.utils import generate_test_email, send_email

router = APIRouter()


@router.post(
    "/test-email/",
    dependencies=[Depends(get_current_active_superuser)],
    status_code=201,
)
def test_email(email_to: EmailStr) -> Message:
    """
    Test emails.
    """
    email_data = generate_test_email(email_to=email_to)
    send_email(
        email_to=email_to,
        subject=email_data.subject,
        html_content=email_data.html_content,
    )
    return Message(message="Test email sent")


@router.get("/ollama/models")
async def read_ollama_models(base_url: str | None = None) -> dict[str, object]:
    """
    List available Ollama models. If base_url is not provided, it uses the internal service URL.
    """
    resolved_base_url = (base_url.strip() if base_url else "http://ollama:11434").rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(f"{resolved_base_url}/api/tags")
            response.raise_for_status()
            data = response.json()
    except Exception:
        raise HTTPException(status_code=502, detail="Unable to load Ollama models")

    models = [m.get("name") for m in data.get("models", []) if m.get("name")]
    unique = sorted(set(models))
    return {"data": unique, "count": len(unique)}
