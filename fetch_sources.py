"""Download the published files that the figure scripts read into sources/.

They are the publisher's files, so they are not redistributed with this repository. They come from
the public PMC Open Access bucket (https://pmc-oa-opendata.s3.amazonaws.com, no account needed),
and each download is checked against the SHA-256 of the copy the scripts were written for. A file
that is already in sources/ is left alone. The figure scripts call fetch() themselves; to run it
on its own: python fetch_sources.py
"""
import hashlib
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ARTICLE = "https://doi.org/10.1038/s41467-026-79605-3"
# (path in this repository, URL, member if the URL is a zip archive, SHA-256 of the file)
FILES = [
    ("sources/41467_2026_79605_MOESM1_ESM.pdf",
     "https://pmc-oa-opendata.s3.amazonaws.com/PMC13816937.1/41467_2026_79605_MOESM1_ESM.pdf",
     None,
     "3250bcfca949234e9db003d6dc2fc600d1d2b92b9be1f644faad5ddde2b905d7"),
    ("sources/10.1038--s41467-026-79605-3.pdf",
     "https://pmc-oa-opendata.s3.amazonaws.com/PMC13816937.1/PMC13816937.1.pdf",
     None,
     "abd45c013e1cb5507e4bf7533b5218daeb0ba255347c1f21802391cb8b212632"),
]


def fetch():
    for path, url, member, sha256 in FILES:
        target = HERE / path
        if target.exists():
            if hashlib.sha256(target.read_bytes()).hexdigest() != sha256:
                print(f"note: {path} is not the copy this script was written for; using it anyway",
                      file=sys.stderr)
            continue
        by_hand = f"Download it by hand from {url} or {ARTICLE} and save it as {path}."
        print(f"downloading {path} from {url}", file=sys.stderr)
        try:
            with urllib.request.urlopen(url, timeout=120) as response:
                data = response.read()
            if member:
                data = zipfile.ZipFile(io.BytesIO(data)).read(member)
        except (OSError, KeyError, zipfile.BadZipFile) as error:
            sys.exit(f"could not download {path}: {error}\n{by_hand}")
        if hashlib.sha256(data).hexdigest() != sha256:
            sys.exit(f"the file at {url} has changed since this script was written "
                     f"(SHA-256 mismatch), so it was not saved.\n{by_hand}")
        target.parent.mkdir(parents=True, exist_ok=True)
        part = target.with_name(target.name + ".part")
        part.write_bytes(data)
        part.replace(target)


if __name__ == "__main__":
    fetch()
