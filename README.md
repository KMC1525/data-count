# Data Count (v1)

Um app de terminal em Python, com visual ASCII (fundo preto, texto e
linhas em branco), que conta a quantidade de dados (imagens, vídeos,
áudios e pastas) dentro de uma pasta principal e todas as suas
sub-pastas.

## Como rodar

Requer apenas Python 3 (nenhuma dependência externa).

```bash
python3 data_count.py
```

Cole o caminho da pasta principal quando for solicitado. O app vai
varrer recursivamente todas as sub-pastas e mostrar:

- Images
- Videos
- Audios
- Other (arquivos não categorizados)
- Folders
- Total (soma de todos os arquivos)

Digite `q` a qualquer momento para sair.

## Categorias reconhecidas

- **Imagens**: jpg, jpeg, png, gif, bmp, tiff, tif, webp, svg, heic, heif, ico, raw, psd
- **Vídeos**: mp4, mkv, avi, mov, wmv, flv, webm, m4v, mpg, mpeg, 3gp, ts, vob
- **Áudios**: mp3, wav, flac, aac, ogg, m4a, wma, aiff, alac, opus, mid, midi

## Próximos passos (ideias para v2)

- Exportar o resultado para CSV/TXT
- Barra de progresso durante o scan
- Filtro por extensão customizada
