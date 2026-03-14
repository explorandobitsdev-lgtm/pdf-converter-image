# PDF para PNG

Script Python para converter um PDF em imagens PNG, cobrindo o rodape com um bloco branco e enquadrando cada pagina em um canvas `1385x770`.

## Arquivos publicados

- `pdf_para_png.py`
- `requirements.txt`
- `README.md`

## Requisitos

- Python 3.13 ou compativel
- Dependencias de `requirements.txt`
- Poppler no Windows

O script ja tenta localizar automaticamente o Poppler dentro da pasta:

`Release-25.12.0-0/poppler-25.12.0/Library/bin`

## Instalacao

```powershell
py -m pip install -r .\requirements.txt
```

## Uso

Coloque o PDF com o nome `arquivo.pdf` na mesma pasta do script e execute:

```powershell
py .\pdf_para_png.py
```

As imagens serao geradas em `output_images/`.
