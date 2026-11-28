"""Run with a local checkout of the datapacks repository as the sole argument."""
from html import escape
import json
from pathlib import Path
import re
import shutil
import sys
import tempfile
from zipfile import ZIP_DEFLATED, ZipFile

SITE = Path(__file__).resolve().parents[2] / "pack-catalog"
TYPES = ("datapacks", "resourcepacks")


def plain_text(component):
    if isinstance(component, str):
        return component
    if isinstance(component, list):
        return "".join(map(plain_text, component))
    if isinstance(component, dict):
        return plain_text(component.get("text", "")) + plain_text(component.get("extra", []))
    return str(component)


def render_catalog(catalog):
    labels = {"datapacks": "Data packs", "resourcepacks": "Resource packs"}
    lines = []
    for kind in TYPES:
        lines.extend([
            f'    <section data-kind="{kind}" aria-labelledby="{kind}">',
            f'      <h2 id="{kind}">{labels[kind]}</h2>',
            '      <ul>',
        ])
        for pack in sorted(catalog, key=lambda item: item["name"].casefold()):
            if pack["kind"] != kind:
                continue
            name, description, icon, archive = (
                escape(pack[key]) for key in ("name", "description", "icon", "archive")
            )
            lines.extend([
                '        <li class="pack">',
                f'          <img src="/pack-catalog/{icon}" alt="" width="24" height="24" loading="lazy">',
                f'          <div><a href="/pack-catalog/{archive}" download>{name}</a>',
                f'            <p>{description}</p></div>',
                '        </li>',
            ])
        lines.extend(['      </ul>', '    </section>'])
    return "\n".join(lines)


def update_page(catalog):
    page = (SITE / "index.html").read_text(encoding="utf-8")
    start = "    <!-- BEGIN GENERATED PACKS -->"
    end = "    <!-- END GENERATED PACKS -->"
    if page.count(start) != 1 or page.count(end) != 1:
        raise ValueError("Expected one generated pack list in index.html")
    before, remainder = page.split(start)
    _, after = remainder.split(end)
    return f"{before}{start}\n{render_catalog(catalog)}\n{end}{after}"


def build(source):
    with tempfile.TemporaryDirectory(dir=SITE) as temp:
        staging = Path(temp)
        catalog = []
        for kind in TYPES:
            roots = sorted((source / kind).glob("*/pack.mcmeta"))
            if not roots:
                raise ValueError(f"No packs found in {source / kind}")
            for metadata in roots:
                folder = metadata.parent
                slug = re.sub(r"[^a-z0-9]+", "-", folder.name.lower()).strip("-")
                target = staging / "files" / kind / slug
                target.mkdir(parents=True)
                shutil.copyfile(folder / "pack.png", target / "pack.png")
                archive = target / f"{slug}.zip"
                payload = folder / ("data" if kind == "datapacks" else "assets")
                if not payload.is_dir():
                    raise ValueError(f"Missing pack payload: {payload}")
                with ZipFile(archive, "w", ZIP_DEFLATED) as output:
                    for file in sorted(folder.rglob("*")):
                        if file.is_file() and not any(part.startswith(".") for part in file.relative_to(folder).parts):
                            output.write(file, file.relative_to(folder))
                description = json.loads(metadata.read_text(encoding="utf-8-sig"))["pack"]["description"]
                catalog.append({
                    "name": folder.name,
                    "kind": kind,
                    "description": re.sub(r"§[0-9a-fk-or]", "", plain_text(description), flags=re.I).strip(),
                    "icon": target.joinpath("pack.png").relative_to(staging).as_posix(),
                    "archive": archive.relative_to(staging).as_posix(),
                    "bytes": archive.stat().st_size,
                })
        (staging / "packs.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (staging / "index.html").write_text(update_page(catalog), encoding="utf-8")
        if (SITE / "files").exists():
            shutil.rmtree(SITE / "files")
        (staging / "files").rename(SITE / "files")
        (staging / "packs.json").replace(SITE / "packs.json")
        (staging / "index.html").replace(SITE / "index.html")


if __name__ == "__main__":
    build(Path(sys.argv[1]))
