"""barudo.io web app: routes, templates and middleware.

Run locally with:  uvicorn app.main:app --reload
"""

import logging
from datetime import date
from pathlib import Path
from typing import Annotated

from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import content
from app.contact import ContactForm

log = logging.getLogger("barudo")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

BASE_DIR = Path(__file__).parent

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)  # no API docs on a personal site
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")

templates = Jinja2Templates(directory=BASE_DIR / "templates")
# Values every template can use without passing them in.
templates.env.globals.update(
    site=content.SITE,
    year=date.today().year,
    nav=[("/", "Home"), ("/projects", "Projects"), ("/media", "Media"), ("/contact", "Contact")],
)


# ----------------------------------------------------------------- helpers


def is_htmx(request: Request) -> bool:
    """True for htmx requests that want a partial.

    Boosted navigation (hx-boost on <body>) still wants the full page, so those
    don't count.
    """
    h = request.headers
    return h.get("HX-Request") == "true" and h.get("HX-Boosted") != "true"


def render(request: Request, name: str, status_code: int = 200, **context) -> HTMLResponse:
    return templates.TemplateResponse(request, name, context, status_code=status_code)


# ------------------------------------------------------------------ routes


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return render(
        request, "home.html", current="/", about=content.ABOUT, projects=content.featured_projects()
    )


@app.get("/projects", response_class=HTMLResponse)
def projects(request: Request):
    return render(request, "projects.html", current="/projects", projects=content.PROJECTS)


@app.get("/media", response_class=HTMLResponse)
def media(request: Request, type: str | None = None):
    active = content.parse_media_kind(type)
    context = dict(
        current="/media",
        active=active,
        kinds=list(content.MediaKind),
        items=content.media_by_kind(active),
    )
    # A filter tab click only needs the tabs + grid, not the whole page.
    template = "partials/media_section.html" if is_htmx(request) else "media.html"
    response = render(request, template, **context)
    response.headers["Vary"] = "HX-Request"
    return response


@app.get("/contact", response_class=HTMLResponse)
def contact_page(request: Request):
    return render(request, "contact.html", current="/contact", form=ContactForm())


@app.post("/contact", response_class=HTMLResponse)
def contact_submit(
    request: Request,
    name: Annotated[str, Form()] = "",
    email: Annotated[str, Form()] = "",
    message: Annotated[str, Form()] = "",
    website: Annotated[str, Form()] = "",  # honeypot: hidden from people, bots fill it in
):
    form = ContactForm.from_input(name, email, message)
    client_ip = request.headers.get("Fly-Client-IP") or (request.client.host if request.client else "?")

    if website:
        # Pretend it worked so the bot moves on, but drop the message.
        log.warning("contact: honeypot triggered ip=%s", client_ip)
        ok = True
    elif form.validate():
        # TODO: deliver the message somewhere (email via Resend/Postmark, a
        # Discord/Slack webhook, or a SQLite table). For now it is only logged.
        log.info("contact: new message name=%r email=%r ip=%s message=%r", form.name, form.email, client_ip, form.message)
        ok = True
    else:
        ok = False

    if is_htmx(request):
        # htmx swaps whatever we return in place of the form.
        if ok:
            return render(request, "partials/contact_success.html", form=form)
        return render(request, "partials/contact_form.html", form=form)

    # No JavaScript: fall back to full pages.
    if ok:
        return render(request, "contact_sent.html", current="/contact", form=form)
    return render(request, "contact.html", status_code=422, current="/contact", form=form)


@app.get("/healthz", response_class=PlainTextResponse)
def healthz():
    return "ok"


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: StarletteHTTPException):
    if exc.status_code == 404:
        return render(request, "404.html", status_code=404, current="")
    return PlainTextResponse(str(exc.detail), status_code=exc.status_code)


# -------------------------------------------------------------- middleware


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["X-Frame-Options"] = "DENY"
    return response
