from pathlib import Path
import shutil
import subprocess
import sys

from PIL import Image, ImageDraw

try:
    from pdf2image import convert_from_path
except ModuleNotFoundError as exc:
    raise SystemExit(
        "Dependencia ausente: instale com 'py -m pip install pdf2image'."
    ) from exc

BASE_DIR = Path(__file__).resolve().parent
TARGET_WIDTH = 1385
TARGET_HEIGHT = 770
PNG_QUALITY = "65-80"
BACKGROUND_COLOR = (0, 0, 0)


def localizar_poppler():
    candidatos = [
        BASE_DIR / "Release-25.12.0-0" / "poppler-25.12.0" / "Library" / "bin",
        BASE_DIR / "poppler" / "Library" / "bin",
    ]

    for caminho in candidatos:
        if (caminho / "pdfinfo.exe").exists():
            return caminho

    return None


def remover_site_rodape(path, altura_bloco=80):
    with Image.open(path) as img:
        img = img.convert("RGB")
        draw = ImageDraw.Draw(img)
        width, height = img.size

        draw.rectangle(
            [(0, height - altura_bloco), (width, height)],
            fill=(255, 255, 255),
        )

        img.save(path, "PNG")
        print(f"Rodape coberto ({altura_bloco}px)")


def enquadrar_com_bordas(path):
    with Image.open(path) as img:
        img = img.convert("RGBA")
        width, height = img.size

        scale = min(TARGET_WIDTH / width, TARGET_HEIGHT / height, 1)
        new_size = (int(width * scale), int(height * scale))
        img = img.resize(new_size, Image.LANCZOS)

        canvas = Image.new(
            "RGBA",
            (TARGET_WIDTH, TARGET_HEIGHT),
            BACKGROUND_COLOR + (255,),
        )

        x = (TARGET_WIDTH - new_size[0]) // 2
        y = (TARGET_HEIGHT - new_size[1]) // 2

        canvas.paste(img, (x, y), img)
        canvas.convert("RGB").save(path, "PNG")

        print(
            f"Enquadrado: {new_size[0]}x{new_size[1]} "
            f"com bordas ate {TARGET_WIDTH}x{TARGET_HEIGHT}"
        )


def otimizar_png(png_path):
    if not shutil.which("pngquant"):
        print("Aviso: pngquant nao encontrado no PATH")
        return

    subprocess.run(
        [
            "pngquant",
            "--force",
            "--quality",
            PNG_QUALITY,
            "--output",
            str(png_path),
            str(png_path),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        check=False,
    )


def pdf_para_png(pdf_path, output_dir="output_images", dpi=200):
    pdf_path = Path(pdf_path)
    output_dir = Path(output_dir)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF nao encontrado: {pdf_path}")

    output_dir.mkdir(exist_ok=True)

    kwargs = {"dpi": dpi}
    poppler_path = localizar_poppler()

    if poppler_path is not None:
        kwargs["poppler_path"] = str(poppler_path)
        print(f"Usando poppler local em: {poppler_path}")
    elif sys.platform.startswith("win"):
        print("Aviso: poppler local nao encontrado; sera usado o PATH do sistema.")

    pages = convert_from_path(str(pdf_path), **kwargs)

    for i, page in enumerate(pages, start=1):
        png_path = output_dir / f"pagina_{i}.png"

        page.save(png_path, "PNG")
        print(f"Pagina {i} convertida")

        remover_site_rodape(png_path, altura_bloco=90)
        enquadrar_com_bordas(png_path)
        otimizar_png(png_path)

        print(f"Final: {png_path}\n")


if __name__ == "__main__":
    pdf_para_png(BASE_DIR / "arquivo.pdf")
