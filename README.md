# Data Count

CLI de terminal em Python (visual ASCII, fundo preto e texto/linhas brancos)
que conta **quantas imagens, vídeos e áudios** existem dentro de uma pasta (e
todas as suas sub-pastas) e **quanto espaço eles ocupam** no computador.

Você **arrasta a pasta para dentro do terminal e a contagem começa sozinha** –
não precisa apertar ENTER.

## Como rodar

Requer apenas Python 3 (nenhuma dependência externa).

```bash
python3 data_count.py
```

Depois é só arrastar uma pasta (ou várias de uma vez) do gerenciador de
arquivos para a janela do terminal. O painel mostra, ao vivo:

- **Imagens**, **Vídeos** e **Áudios** – quantidade e tamanho de cada categoria
- **Mídia** – soma das três categorias
- **No disco** – espaço realmente alocado pela mídia (Linux/macOS)
- Pastas, total de arquivos e tempo
- Detalhe por formato (jpg, mp4, mp3...) no resultado final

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

- **Imagens**: jpg, jpeg, jfif, png, gif, bmp, tiff, tif, webp, avif, svg, heic,
  heif, ico, psd, raw, cr2, cr3, nef, arw, dng, orf, rw2
- **Vídeos**: mp4, mkv, avi, mov, wmv, flv, webm, m4v, mpg, mpeg, 3gp, vob,
  mts, m2ts, ogv
- **Áudios**: mp3, wav, flac, aac, ogg, oga, m4a, wma, aiff, aif, alac, opus,
  mid, midi, amr

`.ts` não é contado como vídeo, para não confundir com arquivos TypeScript.
Para incluir outros formatos, edite `IMAGE_EXT`, `VIDEO_EXT` ou `AUDIO_EXT`
em `data_count.py`.
