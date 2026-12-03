# Render the publication manuscript

The [manuscript](manuscript/README.md) lives in `docs/manuscript/`. Use a clean checkout of the desired manuscript revision, with the manuscript files tracked by Git. The commands below run from that checkout and use the [pinned Template source](https://github.com/docxology/template/tree/87704feae0a4490ef7dad9c931d268e8c30273c2).

Install Git, uv, CPython 3.14, Pandoc 3.14, pandoc-crossref v0.3.26b and XeLaTeX with the packages in the [Template run guide](https://github.com/docxology/template/blob/87704feae0a4490ef7dad9c931d268e8c30273c2/docs/RUN_GUIDE.md). Put the converter binaries on your `PATH`.

```sh
csa_checkout="$PWD"
csa_project="working/$(basename "$csa_checkout")"

git clone https://github.com/docxology/template.git ../csa-manuscript-renderer
cd ../csa-manuscript-renderer
git checkout --detach 87704feae0a4490ef7dad9c931d268e8c30273c2
uv sync --locked --no-dev
mkdir -p projects/working
ln -s "$csa_checkout" "projects/$csa_project"
uv run --no-sync python scripts/pipeline/stage_03_render.py --project "$csa_project"
uv run --no-sync python scripts/pipeline/stage_04_validate.py --project "$csa_project"
```

The combined PDF is under `output/pdf/` in the site checkout. The combined HTML is `output/web/index.html`, and the validation report is under `output/reports/`. Open both formats and check the title, section order and references. Keep these products in the disposable render checkout or copy them to an archive outside the Pages source.
