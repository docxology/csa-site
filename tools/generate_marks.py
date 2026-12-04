"""Build the public web and print marks from locally available, pinned tools."""

import argparse
import base64
import hashlib
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
from xml.etree import ElementTree

from PIL import Image, ImageOps
from PIL.PngImagePlugin import PngInfo

SITE_URL = "https://docxology.github.io/csa-site/"
EDITION = "CSA-SITE-02"
TEMPLATE_COMMIT = "886f31292a1a19383455a371bac2c91af3cc23ed"
STEGO_COMMIT = "923f2a98f32ce82cdb6923c3ed57a532044ce46b"
STEGO_RELEASE = "v0.9.1"
STEGO_ARCHIVE = "steganographer-0.9.1-wasm"
STEGO_SHA256 = "243f2d07d395567a4102b90d5e893830ba4a274aa5cd4be6633ffca7975bbe19"
IDENTITY_KEY = "CSA Artwork Identity"
PACKET_KEY = "CSA STG3 Packet (base64)"


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def invert_qr(png: bytes) -> bytes:
    output = BytesIO()
    with Image.open(BytesIO(png)) as qr:
        ImageOps.invert(qr.convert("L")).save(output, format="PNG", optimize=True)
    return output.getvalue()


def artwork_packet(payload: bytes, archive: Path, scratch: Path) -> bytes:
    archive_bytes = archive.read_bytes()
    if sha256(archive_bytes) != STEGO_SHA256:
        raise ValueError(f"Expected the published {STEGO_RELEASE} Steganographer WASM archive SHA-256")

    with tarfile.open(fileobj=BytesIO(archive_bytes), mode="r:gz") as bundle:
        for filename in ("steganographer_wasm.js", "steganographer_wasm_bg.wasm", "package.json"):
            member = bundle.getmember(f"{STEGO_ARCHIVE}/node/{filename}")
            if not member.isfile():
                raise ValueError(f"Expected a regular file in the pinned bundle: {filename}")
            with bundle.extractfile(member) as source:
                (scratch / filename).write_bytes(source.read())

    # The packet is unsigned public data. Derive its envelope identifiers from its
    # content so rebuilding the same artwork does not change the packet.
    node_code = """
const { readFileSync } = require('node:fs');
const { createHash } = require('node:crypto');
const steganographer = require(process.argv[1]);
const payload = readFileSync(0);
const digest = createHash('sha256').update(payload).digest();
const packet = steganographer.packet_encode(payload, 5, digest.subarray(0, 16), digest.subarray(16, 24), 1);
const decoded = JSON.parse(steganographer.packet_decode(packet));
if (decoded.payload_kind_name !== 'manifest' || !Buffer.from(decoded.body).equals(payload)) {
  throw new Error('The STG3 packet did not round-trip the public artwork record');
}
process.stdout.write(Buffer.from(packet));
"""
    return subprocess.run(
        ["node", "-e", node_code, str(scratch / "steganographer_wasm.js")],
        input=payload,
        stdout=subprocess.PIPE,
        check=True,
    ).stdout


def build_marks(site: Path, template: Path, steganographer_archive: Path) -> None:
    commit = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=template, text=True).strip()
    if commit != TEMPLATE_COMMIT:
        raise ValueError(f"Use docxology/template at {TEMPLATE_COMMIT}")
    subprocess.run(["git", "diff", "--quiet", "HEAD"], cwd=template, check=True)
    sys.path.insert(0, str(template))
    from infrastructure.steganography.barcode_generators import generate_code128, generate_qr_code

    artwork_path = "assets/signal-orbit.webp"
    identity_filename = "signal-identity.png"
    source_bytes = (site / artwork_path).read_bytes()
    identity = {"path": artwork_path, "url": SITE_URL + artwork_path, "sha256": sha256(source_bytes)}
    payload = {"edition": EDITION, **identity}
    payload_text = json.dumps(payload, ensure_ascii=True, sort_keys=True, separators=(",", ":"))
    with TemporaryDirectory(prefix="csa-public-identity-") as temporary:
        packet = artwork_packet(payload_text.encode("ascii"), steganographer_archive, Path(temporary))

    metadata = PngInfo()
    metadata.add_text(IDENTITY_KEY, payload_text)
    metadata.add_text(PACKET_KEY, base64.b64encode(packet).decode("ascii"))
    identity_png = BytesIO()
    with Image.open(BytesIO(source_bytes)) as artwork:
        artwork.convert("RGB").save(identity_png, format="PNG", pnginfo=metadata, optimize=True)

    artifacts = {identity_filename: identity_png.getvalue()}
    marks = []
    qr_payloads = {
        "site": SITE_URL,
        "software": SITE_URL + "software/",
        "hardware": SITE_URL + "hardware/",
        "contact": SITE_URL + "contact/",
        "provenance": SITE_URL + "provenance/",
        "integrity": f"SHA-256 {identity['sha256']}\n{artwork_path}",
    }
    for name, text in qr_payloads.items():
        filename = f"{name}.png"
        artifacts[filename] = generate_qr_code(text, box_size=8, border=4)
        artifacts[f"{name}-inverse.png"] = invert_qr(artifacts[filename])
        marks.append({"id": name, "format": "QR Code", "path": f"assets/marks/{filename}",
                      "payload": text, "sha256": sha256(artifacts[filename])})

    # Keep the native vector bars and discard the generator's external SVG DTD.
    ElementTree.register_namespace("", "http://www.w3.org/2000/svg")
    svg = ElementTree.fromstring(generate_code128(EDITION))
    ElementTree.indent(svg, space="  ")
    artifacts["edition.svg"] = ElementTree.tostring(svg, encoding="utf-8", xml_declaration=True)
    marks.append({"id": "edition", "format": "Code 128", "path": "assets/marks/edition.svg",
                  "payload": EDITION, "sha256": sha256(artifacts["edition.svg"])})

    # Invert the native SVG fills without changing the bars or their quiet zones.
    inverse_fills = {"fill:black": "fill:white", "fill:white": "fill:black"}
    for element in svg.iter():
        style = element.get("style")
        if style:
            rules = style.split(";")
            element.set("style", ";".join(inverse_fills.get(rule, rule) for rule in rules))
    artifacts["edition-inverse.svg"] = ElementTree.tostring(svg, encoding="utf-8", xml_declaration=True)

    for mark in marks:
        path = Path(mark["path"])
        inverse_path = path.with_stem(f"{path.stem}-inverse")
        mark["inverse"] = {
            "path": inverse_path.as_posix(), "sha256": sha256(artifacts[inverse_path.name]),
        }

    manifest = {
        "schema_version": 1,
        "edition": EDITION,
        "dependencies": {
            "template": {"repository": "https://github.com/docxology/template", "commit": TEMPLATE_COMMIT},
            "steganographer": {
                "repository": "https://github.com/docxology/steganographer", "commit": STEGO_COMMIT,
                "release": STEGO_RELEASE, "artifact": f"{STEGO_ARCHIVE}.tar.gz", "sha256": STEGO_SHA256,
            },
        },
        "artwork": {
            "source": identity,
            "identity_copy": {
                "path": f"assets/marks/{identity_filename}", "sha256": sha256(artifacts[identity_filename]),
                "public_payload": payload, "png_text_key": IDENTITY_KEY,
                "packet": {
                    "format": "STG3 v1", "signed": False, "encoding": "base64", "png_text_key": PACKET_KEY,
                    "sha256": sha256(packet),
                },
            },
        },
        "marks": marks,
    }
    artifacts["manifest.json"] = (json.dumps(manifest, indent=2) + "\n").encode("utf-8")
    output = site / "assets" / "marks"
    output.mkdir(exist_ok=True)
    with TemporaryDirectory(prefix=".marks-", dir=output.parent) as temporary:
        staging = Path(temporary)
        for name, data in artifacts.items():
            (staging / name).write_bytes(data)
        for name in artifacts:
            (staging / name).replace(output / name)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=(
            "Run with the pinned template's Python environment (uv sync --locked "
            "--no-default-groups --extra steganography), Git, and Node.js. "
            f"Provide docxology/template at {TEMPLATE_COMMIT} and the published "
            f"docxology/steganographer {STEGO_RELEASE} {STEGO_ARCHIVE}.tar.gz archive. "
            "The generator uses local dependencies and the deployed site serves static files."
        ),
    )
    parser.add_argument("--template", type=Path, required=True, help="pinned template checkout")
    parser.add_argument("--steganographer-wasm", type=Path, required=True, help="pinned release archive (.tar.gz)")
    parser.add_argument("--site-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    build_marks(args.site_root.resolve(), args.template.resolve(), args.steganographer_wasm.resolve())


if __name__ == "__main__":
    main()
