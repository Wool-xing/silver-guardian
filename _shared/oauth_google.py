"""Google OAuth2 login — shared across all 5 products.

Usage per product:
1. Set GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET in .env
2. Add google_id field to User model
3. Include oauth_router in main.py
4. Frontend: redirect to /auth/google/authorize
"""
import os
import logging
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import RedirectResponse
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
import httpx

logger = logging.getLogger(__name__)

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


def get_google_config():
    client_id = os.getenv("GOOGLE_CLIENT_ID", "")
    client_secret = os.getenv("GOOGLE_CLIENT_SECRET", "")
    if not client_id or not client_secret:
        raise HTTPException(status_code=501, detail="Google OAuth not configured")
    return client_id, client_secret


def create_oauth_router(
    get_db,
    create_access_token,
    create_refresh_token,
    hash_password,
    User,
    redirect_uri_template: str = "/api/auth/google/callback",
) -> APIRouter:
    """Create OAuth router with product-specific dependencies injected.

    Args:
        get_db: AsyncSession dependency
        create_access_token: token factory
        create_refresh_token: token factory
        hash_password: password hasher
        User: User model class
        redirect_uri_template: callback path template
    """

    router = APIRouter(prefix="/auth/google", tags=["oauth"])

    @router.get("/authorize")
    async def google_authorize(request: Request):
        client_id, _ = get_google_config()
        redirect_uri = str(request.base_url).rstrip("/") + redirect_uri_template
        params = {
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": "openid email profile",
            "access_type": "offline",
            "prompt": "consent",
        }
        auth_url = GOOGLE_AUTH_URL + "?" + "&".join(f"{k}={v}" for k, v in params.items())
        return RedirectResponse(auth_url)

    @router.get("/callback")
    async def google_callback(
        request: Request,
        code: str = "",
        db: AsyncSession = get_db(),
    ):
        if not code:
            raise HTTPException(status_code=400, detail="Missing authorization code")

        client_id, client_secret = get_google_config()
        redirect_uri = str(request.base_url).rstrip("/") + redirect_uri_template

        # Exchange code for tokens
        async with httpx.AsyncClient() as client:
            token_resp = await client.post(
                GOOGLE_TOKEN_URL,
                data={
                    "client_id": client_id,
                    "client_secret": client_secret,
                    "code": code,
                    "grant_type": "authorization_code",
                    "redirect_uri": redirect_uri,
                },
            )
            if token_resp.status_code != 200:
                logger.error("Google token exchange failed: %s", token_resp.text)
                raise HTTPException(status_code=401, detail="OAuth token exchange failed")

            token_data = token_resp.json()
            access_token = token_data.get("access_token")

            # Get user info
            user_resp = await client.get(
                GOOGLE_USERINFO_URL,
                headers={"Authorization": f"Bearer {access_token}"},
            )
            if user_resp.status_code != 200:
                raise HTTPException(status_code=401, detail="Failed to get user info")

            user_info = user_resp.json()
            google_id = user_info.get("id")
            email = user_info.get("email", "")
            name = user_info.get("name", "")
            picture = user_info.get("picture", "")

        if not google_id:
            raise HTTPException(status_code=401, detail="Invalid Google account")

        # Find or create user
        result = await db.execute(select(User).where(User.google_id == google_id))
        user = result.scalars().first()

        if not user and email:
            # Try email match
            result = await db.execute(select(User).where(User.email == email))
            user = result.scalars().first()
            if user:
                user.google_id = google_id
                await db.commit()

        if not user:
            # Create new user
            from app.api import auth as auth_module
            if hasattr(auth_module, "ensure_demo_user"):
                pass  # demo data will be seeded below

            user = User(
                email=email,
                google_id=google_id,
                full_name=name,
                phone="",
                hashed_password=hash_password(os.urandom(16).hex()),
            )
            db.add(user)
            await db.flush()
            # Seed demo data for new users
            try:
                if hasattr(auth_module, "seed_demo_data"):
                    await auth_module.seed_demo_data(user.id, db)
                elif hasattr(auth_module, "ensure_demo_user"):
                    pass
            except Exception:
                pass
            await db.commit()
            await db.refresh(user)

        jwt_access = create_access_token(str(user.id))
        jwt_refresh = create_refresh_token(str(user.id))

        return {
            "access_token": jwt_access,
            "refresh_token": jwt_refresh,
            "user_id": str(user.id),
            "email": email,
            "name": name,
        }

    return router
