# barudo.io (Python)

Personal site built with **FastAPI + Jinja2 + htmx + Tailwind CSS**.

Pages: Home, Projects, Media (htmx filter tabs), Contact (htmx form).

## Prerequisites

- **Python 3.12+**
- **[uv](https://docs.astral.sh/uv/)** for dependencies and virtualenvs (`pip install uv`, or see their install page).
  Plain pip works too, see below.
- **make** and **curl** for the Tailwind standalone CLI (no Node needed).

## Run it locally

```sh
uv sync                    # creates .venv and installs everything
make tailwind-install      # downloads Tailwind CLI to ./bin (once)
make dev
```

Open **http://localhost:8000**. Editing Python restarts the server, editing a
template shows up on the next refresh, and Tailwind rebuilds the CSS on save.

Run the tests with `make test` (or `uv run pytest`).

### Without uv

```sh
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install fastapi jinja2 python-multipart "uvicorn[standard]" pytest httpx2
./bin/tailwindcss -i assets/input.css -o app/static/css/styles.css --watch   # in one terminal
uvicorn app.main:app --reload                                                 # in another
```

> On Windows without WSL, download `tailwindcss-windows-x64.exe` from the
> [Tailwind releases](https://github.com/tailwindlabs/tailwindcss/releases) into `bin/`.
> If your network blocks GitHub downloads, `npx @tailwindcss/cli -i assets/input.css -o app/static/css/styles.css --watch` works too.

## Where things live

| Path | What |
| --- | --- |
| `app/content.py` | **All site text**: name, bio, socials, projects, media. Edit this first. |
| `app/main.py` | Routes, htmx partial logic, 404 page, middleware |
| `app/contact.py` | Contact form validation (plain Python, easy to test) |
| `app/templates/` | Jinja2 templates. `base.html` is the layout, `partials/` are what htmx swaps in |
| `app/static/` | htmx, favicon, images, built CSS |
| `assets/input.css` | Tailwind entry file |
| `tests/test_app.py` | pytest tests for every page and the form |

## How htmx is used

- `hx-boost` on `<body>` turns normal links into fast AJAX page swaps.
- **Media tabs** do `hx-get="/media?type=video"`. The server sees the `HX-Request`
  header and returns only `partials/media_section.html`, which replaces the old one.
- **Contact form** does `hx-post="/contact"`. The server returns either the form
  with errors or a thank-you box, swapped in place. It also works with JavaScript off.

## Contact form

The handler validates, checks a hidden honeypot field, and logs the message.
To actually receive messages, replace the `TODO` in `app/main.py` with an email
API (Resend, Postmark) or a Discord/Slack webhook.

## Deploy (cheap)

### Fly.io (scales to zero, typically a few dollars a month or less)

```sh
fly launch --no-deploy     # reuse fly.toml; pick a unique app name
fly deploy
fly certs add barudo.io    # then add the DNS records it prints
```

### Any small VPS

```sh
docker build -t barudo .
docker run -d --restart unless-stopped -p 8080:8080 barudo
```

Put Caddy in front for automatic HTTPS: `barudo.io { reverse_proxy localhost:8080 }`.

## Practice ideas

- Send contact messages to your email or a Discord webhook.
- Add a project detail page at `/projects/{slug}`.
- Move content into a SQLite database with `sqlite3`.
- Add a blog that renders Markdown files from a `posts/` folder.
