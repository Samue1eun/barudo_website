"""All of the site's editable content.

Everything here is placeholder text. Edit these values to make the site yours;
a personal site this size doesn't need a database.
"""

from dataclasses import dataclass, field
from enum import StrEnum


@dataclass(frozen=True)
class Link:
    label: str
    url: str


@dataclass(frozen=True)
class Site:
    name: str
    handle: str
    tagline: str
    description: str
    email: str
    location: str
    socials: list[Link]


SITE = Site(
    name="Barudo",
    handle="barudo",
    tagline="Builder, tinkerer, occasional writer.",
    description="Personal site of Barudo: projects, media and a way to get in touch.",
    email="hello@barudo.io",
    location="Somewhere on Earth",
    socials=[
        Link("GitHub", "https://github.com/your-handle"),
        Link("LinkedIn", "https://www.linkedin.com/in/your-handle"),
        Link("YouTube", "https://www.youtube.com/@your-handle"),
    ],
)

# Short bio on the home page, one string per paragraph.
ABOUT = [
    "Hi, I'm Barudo. I build software and like to understand how things work all the way down.",
    "This site is written in Python with FastAPI, Jinja2 and htmx, so pages stay fast without a JavaScript framework.",
    "Replace this text with a few sentences about who you are and what you care about.",
]


# ---------------------------------------------------------------- projects


@dataclass(frozen=True)
class Project:
    slug: str  # used as the #anchor on the projects page
    title: str
    summary: str
    description: str
    year: int
    tags: list[str] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    featured: bool = False  # shown on the home page


# Newest first.
PROJECTS = [
    Project(
        slug="barudo-io",
        title="barudo.io",
        summary="This website, built with FastAPI and htmx.",
        description="A personal site written in Python with FastAPI, Jinja2, Tailwind and htmx. Deployed as a small Docker container.",
        year=2026,
        tags=["Python", "FastAPI", "htmx", "Tailwind"],
        links=[Link("Source", "https://github.com/your-handle/barudo.io")],
        featured=True,
    ),
    Project(
        slug="project-two",
        title="Project Two",
        summary="A one-line pitch for something you built.",
        description="Describe the problem, what you built, and what you learned. Two or three sentences is plenty.",
        year=2025,
        tags=["CLI", "Python"],
        links=[Link("Source", "https://github.com/your-handle/project-two")],
        featured=True,
    ),
    Project(
        slug="project-three",
        title="Project Three",
        summary="Another placeholder project.",
        description="Maybe a web app, a hardware hack, or a data project. Link a demo if you have one.",
        year=2025,
        tags=["Web", "PostgreSQL"],
        links=[
            Link("Demo", "https://example.com"),
            Link("Source", "https://github.com/your-handle/project-three"),
        ],
        featured=True,
    ),
    Project(
        slug="project-four",
        title="Project Four",
        summary="An older project worth keeping around.",
        description="Older work still shows range. Keep the description short.",
        year=2023,
        tags=["Python", "Data"],
    ),
]


def featured_projects() -> list[Project]:
    return [p for p in PROJECTS if p.featured]


# ------------------------------------------------------------------- media


class MediaKind(StrEnum):
    """Each kind gets a filter tab on the media page, in this order."""

    VIDEO = "video"
    PHOTO = "photo"
    WRITING = "writing"
    TALK = "talk"

    @property
    def label(self) -> str:
        return {"video": "Videos", "photo": "Photos", "writing": "Writing", "talk": "Talks"}[self.value]


@dataclass(frozen=True)
class MediaItem:
    """One tile on the media page.

    For videos, set youtube_id to embed the player. For photos, put the image in
    app/static/img and set image="/static/img/<file>". Other kinds link out via url.
    """

    kind: MediaKind
    title: str
    caption: str = ""
    date: str = ""  # free text, e.g. "Mar 2026"
    url: str = ""
    youtube_id: str = ""
    image: str = ""


# Newest first.
MEDIA = [
    MediaItem(MediaKind.VIDEO, "Placeholder video", "Swap the YouTube ID for one of yours.", "Nov 2026", youtube_id="aqz-KE-bpKQ"),
    MediaItem(MediaKind.PHOTO, "Placeholder photo", "Drop images into app/static/img.", "Oct 2026", image="/static/img/placeholder.svg"),
    MediaItem(MediaKind.WRITING, "Why I built my site with htmx", "A short post about picking boring, fast tools.", "Sep 2026", url="https://example.com/post"),
    MediaItem(MediaKind.TALK, "A talk you gave", "Meetup or conference name.", "Jun 2026", url="https://example.com/talk"),
    MediaItem(MediaKind.PHOTO, "Another photo", "Captions are optional.", "May 2026", image="/static/img/placeholder.svg"),
]


def media_by_kind(kind: MediaKind | None) -> list[MediaItem]:
    """Filter MEDIA. None means everything."""
    if kind is None:
        return MEDIA
    return [m for m in MEDIA if m.kind == kind]


def parse_media_kind(value: str | None) -> MediaKind | None:
    """Turn a ?type= query value into a MediaKind, or None if unknown/missing."""
    try:
        return MediaKind(value) if value else None
    except ValueError:
        return None
