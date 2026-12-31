"""CPCB's daily bulletin: the official AQI of every city at 4 pm, published as a PDF a few minutes later."""
import base64
import datetime as dt
import http.client
import io
import re
import ssl
import time
import urllib.parse

import certifi
import pandas as pd
import pdfplumber
from cryptography import x509
from cryptography.hazmat.primitives.serialization import Encoding
from cryptography.x509.oid import AuthorityInformationAccessOID as Access

HOST = "cpcb.gov.in"
WHO = {"User-Agent": "smog-globe (github.com/Vedantsg23/smog-globe)"}
# the bulletin's name for a city, where the model knows it by another
ALIASES = {"Aurangabad (Maharashtra)": "Aurangabad"}


def fetch(url: str, check: ssl.SSLContext | None = None, tries=8) -> bytes | None:
    """The file at this address, or None if the site says there is none."""
    to = urllib.parse.urlsplit(url)
    for attempt in range(1, tries + 1):
        try:
            # a server that takes the call but never says hello is dropped fast, one that talks gets time
            line = http.client.HTTPSConnection(to.netloc, timeout=10, context=check) if to.scheme == "https" else http.client.HTTPConnection(to.netloc, timeout=10)
            line.connect()
            line.sock.settimeout(90)
            line.request("GET", f"{to.path}?{to.query}" if to.query else to.path, headers=WHO)
            answer = line.getresponse()
            body = answer.read()
            line.close()
        except (OSError, http.client.HTTPException) as e:
            problem, wait = e, attempt
        else:
            if answer.status == 200:
                return body
            if answer.status in (403, 404):
                return None
            problem, wait = f"{answer.status} {body[:200]!r}", 65 if answer.status == 429 else 5 * attempt
        if attempt == tries:
            raise ConnectionError(f"no luck with {to.netloc}: {problem}")
        time.sleep(wait)


def checked() -> ssl.SSLContext:
    """What Python needs to be sure that it is talking to CPCB.

    The site leaves the middle certificate out of its chain. Browsers fetch it from the address
    written in the site's own certificate, so this does too. The whole chain is then checked against
    the usual roots, so a wrong or forged certificate is still refused.
    """
    check = ssl.create_default_context(cafile=certifi.where())
    check.verify_flags &= ~ssl.VERIFY_X509_PARTIAL_CHAIN  # the chain must reach a root
    own = x509.load_pem_x509_certificate(ssl.get_server_certificate((HOST, 443), timeout=60).encode())
    for place in own.extensions.get_extension_for_class(x509.AuthorityInformationAccess).value:
        if place.access_method == Access.CA_ISSUERS:
            middle = x509.load_der_x509_certificate(fetch(place.access_location.value))
            check.load_verify_locations(cadata=middle.public_bytes(Encoding.PEM).decode())
    return check


def download(day: dt.date, check: ssl.SSLContext) -> bytes | None:
    """The bulletin of one day, or None if it isn't out."""
    name = base64.b64encode(f"daily_aqi_bulletin/AQI_Bulletin_{day:%Y%m%d}.pdf".encode()).decode()
    file = fetch(f"https://{HOST}/backend/api/public-files?code={urllib.parse.quote(name, safe='')}", check)
    return file if file and file.startswith(b"%PDF") else None


def read(file: bytes, day: dt.date, known: list[str]) -> pd.DataFrame:
    """One row per city: the AQI, the pollutant behind it, and how many of its stations took part."""
    plain = lambda name: re.sub(r"[^a-z]", "", name.lower())
    names = {plain(n): n for n in known}
    rows = []
    with pdfplumber.open(io.BytesIO(file)) as pdf:
        title = re.search(r"Air Quality Index on (\w+ \d+, \d{4}) @ 4 PM", pdf.pages[0].extract_text())
        if not title or dt.datetime.strptime(title[1], "%b %d, %Y").date() != day:
            raise ValueError(f"this is not the bulletin of {day}: {title and title[1]}")
        for page in pdf.pages:
            # the tolerance keeps the small print of PM2.5 and O3 on its line
            for table in page.extract_tables({"text_y_tolerance": 6}):
                for row in table:
                    cells = [" ".join((c or "").split()) for c in row]
                    if len(cells) != 6 or not cells[0].isdigit():
                        continue
                    city = ALIASES.get(cells[1], names.get(plain(cells[1]), cells[1]))
                    stations, of = map(int, cells[5].split("/"))
                    rows.append((city, int(cells[3]), cells[4], stations, of))
    table = pd.DataFrame(rows, columns=["city", "aqi", "main", "stations", "of"])
    if len(table) < 100 or not table.aqi.between(1, 500).all():
        raise ValueError(f"the bulletin of {day} doesn't read as usual: {len(table)} cities")
    # Kalyan is listed twice, once for each group of its stations. The archive keeps the second.
    table = table.drop_duplicates("city", keep="last").sort_values("city")
    table.insert(0, "day", day.isoformat())
    return table.reset_index(drop=True)
