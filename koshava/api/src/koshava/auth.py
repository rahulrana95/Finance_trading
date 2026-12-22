"""Sign in with Google, sign out, and the dependency that guards every other API route."""

from collections.abc import Callable
from dataclasses import dataclass
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response, status
from pydantic import BaseModel

from koshava import session as sessions
from koshava.clock import Clock
from koshava.config import Settings
from koshava.constants import CSRF_HEADER, SESSION_IDLE, Mode
from koshava.google_auth import AuthError, TokenVerifier

NOT_CONFIGURED = "Sign-in is not configured on this server."
NOT_INVITED = "This Google account is not invited."
SIGNED_OUT = "Please sign in."


class GoogleLogin(BaseModel):
    credential: str


class Me(BaseModel):
    email: str
    mode: Mode


@dataclass(frozen=True)
class AuthContext:
    settings: Settings
    verifier: TokenVerifier
    clock: Clock

    def signer(self) -> sessions.SessionSigner:
        secret = self.settings.secret()
        if secret is None:
            raise HTTPException(status.HTTP_503_SERVICE_UNAVAILABLE, NOT_CONFIGURED)
        return sessions.SessionSigner(secret)

    def set_cookie(self, response: Response, session: sessions.Session) -> None:
        response.set_cookie(
            sessions.COOKIE,
            self.signer().issue(session),
            max_age=int(SESSION_IDLE.total_seconds()),
            httponly=True,
            secure=self.settings.cookie_secure,
            samesite="lax",
            path="/",
        )


def require_csrf_header(
    x_koshava: Annotated[str | None, Header(alias=CSRF_HEADER)] = None,
) -> None:
    """A custom header cannot be sent cross-site without CORS, which this server never allows."""
    if x_koshava != "1":
        raise HTTPException(status.HTTP_403_FORBIDDEN, f"Missing {CSRF_HEADER} header.")


def user_dependency(ctx: AuthContext) -> Callable[[Request, Response], str]:
    """The signed-in email; renews the cookie while the person keeps using the app."""

    def current_user(request: Request, response: Response) -> str:
        token = request.cookies.get(sessions.COOKIE)
        signer = ctx.signer()
        now = ctx.clock()
        found = signer.read(token, now) if token else None
        if found is None or found.email not in ctx.settings.allowed():
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, SIGNED_OUT)
        renewed = sessions.renew(found, now)
        if renewed is not None:
            ctx.set_cookie(response, renewed)
        return found.email

    return current_user


def router(ctx: AuthContext) -> APIRouter:
    api = APIRouter(prefix="/api")
    user = Depends(user_dependency(ctx))

    @api.post("/auth/google", dependencies=[Depends(require_csrf_header)])
    def sign_in(body: GoogleLogin, response: Response) -> Me:
        ctx.signer()
        try:
            email = ctx.verifier.verify(body.credential)
        except AuthError as exc:
            raise HTTPException(status.HTTP_401_UNAUTHORIZED, str(exc)) from exc
        if email not in ctx.settings.allowed():
            raise HTTPException(status.HTTP_403_FORBIDDEN, NOT_INVITED)
        ctx.set_cookie(response, sessions.start(email, ctx.clock()))
        return Me(email=email, mode=Mode.PAPER)

    @api.post(
        "/auth/logout",
        status_code=status.HTTP_204_NO_CONTENT,
        dependencies=[Depends(require_csrf_header)],
    )
    def sign_out(response: Response) -> None:
        response.delete_cookie(
            sessions.COOKIE, path="/", secure=ctx.settings.cookie_secure, httponly=True
        )

    @api.get("/me")
    def me(email: Annotated[str, user]) -> Me:
        return Me(email=email, mode=Mode.PAPER)

    return api
