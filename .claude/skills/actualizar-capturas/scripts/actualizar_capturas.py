# Compone y optimiza las imágenes del README a partir de los pantallazos.
#   python actualizar_capturas.py --shots DIR --portada P.png --reproductor R.png
# Escribe docs/img/historias.jpg, docs/img/portada.png y docs/img/reproductor.png.
import argparse
import os

from PIL import Image

# Pantallazos que componen la franja de historias, en orden.
PANELS = ["02-grupo-portada", "04-grupo-tema", "05-grupo-dia", "07-grupo-ticket", "10-persona-estado"]
PANEL_W, PANEL_H = 300, 649
CARBON = (11, 11, 15)  # fondo carbón de la marca, por si un panel no cubre el ancho


def quantize(im: Image.Image) -> Image.Image:
    return im.convert("RGB").quantize(colors=256, method=Image.MEDIANCUT, dither=Image.FLOYDSTEINBERG)


def compose_historias(shots_dir: str, out_path: str) -> None:
    canvas = Image.new("RGB", (PANEL_W * len(PANELS), PANEL_H), CARBON)
    for i, name in enumerate(PANELS):
        src = os.path.join(shots_dir, name + ".png")
        if not os.path.exists(src):
            raise SystemExit(f"Falta el pantallazo {src}")
        panel = Image.open(src).convert("RGB").resize((PANEL_W, PANEL_H), Image.LANCZOS)
        canvas.paste(panel, (i * PANEL_W, 0))
    canvas.save(out_path, quality=85, optimize=True, progressive=True)


def save_optimized(src_path: str, out_path: str, size: tuple[int, int] | None = None) -> None:
    im = Image.open(src_path).convert("RGB")
    if size and im.size != size:
        im = im.resize(size, Image.LANCZOS)
    quantize(im).save(out_path, optimize=True)


def report(path: str) -> None:
    im = Image.open(path)
    print(f"{path}: {im.size[0]}x{im.size[1]}, {os.path.getsize(path) // 1024} KB")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--shots", required=True, help="directorio con los pantallazos numerados")
    ap.add_argument("--portada", required=True, help="PNG de la portada (780x1688)")
    ap.add_argument("--reproductor", required=True, help="PNG del reproductor abierto")
    ap.add_argument("--out-dir", default="docs/img")
    args = ap.parse_args()

    compose_historias(args.shots, os.path.join(args.out_dir, "historias.jpg"))
    save_optimized(args.portada, os.path.join(args.out_dir, "portada.png"))
    save_optimized(args.reproductor, os.path.join(args.out_dir, "reproductor.png"), (390, 844))

    for name in ("historias.jpg", "portada.png", "reproductor.png"):
        report(os.path.join(args.out_dir, name))


if __name__ == "__main__":
    main()