"""Verify the INFOMAR source image before plotting the catalogue detail."""

from hashlib import sha256

from fetch import CACHE, GSI, session


def preview(site):
    """Retrieve the original image once and verify its checksum."""
    path = CACHE / "contact-preview.jpg"
    if not path.is_file():
        assert site.url_image.startswith(
            GSI + "/downloads/Marine/Data/Shipwrecks/Image/"
        )
        r = session.get(site.url_image, timeout=90)
        r.raise_for_status()
        path.write_bytes(r.content)
    raw = path.read_bytes()
    print("preview SHA256", sha256(raw).hexdigest())
    if (
        sha256(raw).hexdigest()
        != "902a0271f991fe2541d34541f5a9a4d75d48e994d7c5bd44f82e120a44dac25a"
    ):
        raise ValueError(
            "Preview changed. Check the scale, window and colour ramp again."
        )
