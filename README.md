# Data Count

CLI de terminal em Python (visual ASCII, fundo preto e texto/linhas brancos)
que conta **quantas imagens** existem dentro de uma pasta (e todas as suas
sub-pastas) e **quanto espaço elas ocupam** no computador.

Você **arrasta a pasta para dentro do terminal e a contagem começa sozinha** –
não precisa apertar ENTER.

## Como rodar

Requer apenas Python 3 (nenhuma dependência externa).

```bash
python3 data_count.py
```

Depois é só arrastar uma pasta (ou várias de uma vez) do gerenciador de
arquivos para a janela do terminal. O painel mostra, ao vivo:

- **Imagens** – quantidade encontrada
- **Tamanho** – soma do tamanho dos arquivos de imagem
- **No disco** – espaço realmente alocado (Linux/macOS)
- Pastas, total de arquivos e tempo
- Detalhe por formato (jpg, png, webp...) no resultado final

Depois do resultado o app já fica esperando a próxima pasta. Digite `q`
(ou Ctrl+D) para sair; Ctrl+C durante a contagem mostra o resultado parcial.

### Outras formas de usar

```bash
python3 data_count.py ~/Fotos            # conta direto e sai
python3 data_count.py ~/Fotos ~/Desktop  # soma várias pastas
```

No Windows também dá para arrastar a pasta em cima do arquivo `data_count.py`.

## Como o "arrastar e soltar" funciona

Ao soltar um item no terminal, ele cola o caminho como texto. O app detecta
essa colagem (via *bracketed paste*, ou por uma rajada de texto seguida de uma
pausa) e inicia a contagem. Caminhos com espaços, entre aspas, `file://` e
vários itens de uma vez são entendidos. Links simbólicos não são seguidos.
Também dá para colar/digitar o caminho e apertar ENTER.

## Formatos reconhecidos

jpg, jpeg, jfif, png, gif, bmp, tiff, tif, webp, avif, svg, heic, heif, ico,
psd, raw, cr2, cr3, nef, arw, dng, orf, rw2

(edite `IMAGE_EXT` em `data_count.py` para incluir outros)
