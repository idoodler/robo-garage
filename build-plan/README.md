# PARKERA build plan

IKEA-style build plan for the robot garage: IKEA METOD 60 × 60 × 80 + plywood / MDF parts you cut yourself.
One PDF per door type, in English and German.

| Door | What it does | English | Deutsch |
|---|---|---|---|
| FÄLLA (flap out) | flap swings up and out to level | [PDF](en/parkera-falla-build-plan.pdf) | [PDF](de/parkera-falla-bauanleitung.pdf) |
| HISSA (lift door) | lift door slides straight up behind VEDDINGE, no light barrier | [PDF](en/parkera-hissa-build-plan.pdf) | [PDF](de/parkera-hissa-bauanleitung.pdf) |
| VIPPA (up & over) | door tilts up and slides in above the robot | [PDF](en/parkera-vippa-build-plan.pdf) | [PDF](de/parkera-vippa-bauanleitung.pdf) |
| LYFTA (parallel lift) | door moves out, then up, stays upright | [PDF](en/parkera-lyfta-build-plan.pdf) | [PDF](de/parkera-lyfta-bauanleitung.pdf) |

The printed door parts are in [`doors/`](../doors/README.md).

| Pages | What |
|---|---|
| 1–3 | cover, tools, measure first, IKEA parts, other parts, hardware |
| 4–10 | cut list, cutting diagrams, every part with its holes |
| 11 → end | steps 1–19: cabinet, drawer, light barrier, door, electronics, final test |

## Build the PDFs

```sh
pip install reportlab numpy pillow shapely
python3 build-plan/make_plan.py              # all 4 doors, English + German
python3 build-plan/make_plan.py LYFTA        # one door
python3 build-plan/make_plan.py FALLA en     # one door, English only
```

The PDFs land in `build-plan/en/` and `build-plan/de/`. Same input gives the same files (reproducible).

| Needs | For |
|---|---|
| Python 3, `reportlab`, `numpy`, `Pillow`, `shapely` | everything |
| Font DejaVu Sans (Debian/Ubuntu `fonts-dejavu-core`, Arch `ttf-dejavu`); other folder: set `PARKERA_FONTS` | everything |
| `pdftoppm` (poppler-utils) | German: German text that would run into a drawing is set a little smaller |
| `simulator/door2d.json` | door shapes (same outlines as the simulator) |

The German build prints a short report per door: texts made smaller, texts still too long, new overlaps, and
English strings without a German version (`MISSING`). All counts should be 0 except "shrunk".

## Files

| File | What is inside |
|---|---|
| `make_plan.py` | start here: builds the PDFs, German fit report |
| `plan.py` | pages 1–10 |
| `steps.py`, `doorsteps.py` | assembly steps (`doorsteps.py`: door steps of FÄLLA, HISSA, VIPPA) |
| `variant.py` | the 4 doors: parts, hardware list, tests |
| `geometry.py` | every cabinet number (mm) + the 3D model |
| `doorgeo.py` | door parts from `simulator/door2d.json` |
| `render3d.py` | line-art 3D renderer |
| `sheet2d.py`, `pdfkit.py` | 2D drawings, dimensions, text, icons |
| `i18n.py`, `i18n_de.py` | translation: `tr()` and every German string |

New or changed English text: add the German line to `i18n_de.py`. Keep the numbers in the same order:
strings that differ only in numbers (other doors) use the same entry.

## Deutsch

Bauanleitung im IKEA-Stil für die Roboter-Garage: IKEA METOD 60 × 60 × 80 + Zuschnitt aus Sperrholz und MDF.
Eine PDF je Tür (Tabelle oben, Spalte „Deutsch“). Neu bauen: Befehle unter „Build the PDFs“.
