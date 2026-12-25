"""Write the site into site/public.

    python -m pages.build
"""

from . import desk, home, work
from .kit import PUBLIC, SITE


def main():
    home.build()
    work.build()
    desk.build()
    names = ["", "changes", "campaigns", "partners", "reports", "library", "method", "report"]
    (PUBLIC / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + "".join(f"<url><loc>{SITE}/{n}</loc></url>" for n in names) + "</urlset>\n")
    (PUBLIC / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    print(len(names) - 1, "pages written")


if __name__ == "__main__":
    main()
