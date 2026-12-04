#!/usr/bin/env python3
"""
Data Count
----------
CLI de terminal (ASCII) que conta quantas imagens, videos e audios existem
dentro de uma ou mais pastas (e sub-pastas) e quanto espaco eles ocupam no
computador.

Como usar:
    python3 data_count.py                 # abre o app e espera voce arrastar
                                          # uma pasta para dentro do terminal
    python3 data_count.py PASTA [PASTA..] # conta direto e sai
    (no Windows tambem da para arrastar a pasta em cima do arquivo .py)

Arrastar e soltar:
    Ao soltar uma pasta/arquivo na janela do terminal, o terminal "cola" o
    caminho. O app detecta essa colagem e comeca a contar imediatamente,
    sem precisar apertar ENTER.
"""

import codecs
import os
import re
import shlex
import sys
import time
from pathlib import Path
from urllib.parse import unquote, urlparse

# ---------------------------------------------------------------------------
# ESTILO (texto branco, fundo preto, linhas brancas)
# ---------------------------------------------------------------------------

RESET = "\x1b[0m"
BG_BLACK = "\x1b[40m"
FG_WHITE = "\x1b[97m"
BOLD = "\x1b[1m"
HIDE_CURSOR = "\x1b[?25l"
SHOW_CURSOR = "\x1b[?25h"

STYLE = f"{BG_BLACK}{FG_WHITE}"
WIDTH = 62

USE_COLOR = sys.stdout.isatty()
LIVE = sys.stdout.isatty()  # redesenho "ao vivo" so faz sentido em terminal


def paint(s, bold=False):
    if not USE_COLOR:
        return s
    return f"{STYLE}{BOLD if bold else ''}{s}{RESET}"


def enable_ansi_on_windows():
    if os.name == "nt":
        os.system("")  # liga o processamento de ANSI no Windows 10+


def clear_screen():
    if USE_COLOR:
        sys.stdout.write("\x1b[2J\x1b[H")
        sys.stdout.flush()


# ---------------------------------------------------------------------------
# CATEGORIAS DE MIDIA
# ---------------------------------------------------------------------------

IMAGE_EXT = {
    ".jpg", ".jpeg", ".jfif", ".png", ".gif", ".bmp", ".tiff", ".tif",
    ".webp", ".avif", ".svg", ".heic", ".heif", ".ico", ".psd",
    ".raw", ".cr2", ".cr3", ".nef", ".arw", ".dng", ".orf", ".rw2",
}

# ".ts" fica de fora de proposito: em pastas de codigo e TypeScript.
VIDEO_EXT = {
    ".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v",
    ".mpg", ".mpeg", ".3gp", ".vob", ".mts", ".m2ts", ".ogv",
}

AUDIO_EXT = {
    ".mp3", ".wav", ".flac", ".aac", ".ogg", ".oga", ".m4a", ".wma",
    ".aiff", ".aif", ".alac", ".opus", ".mid", ".midi", ".amr",
}

# (chave, rotulo, extensoes) - a ordem e a do painel
CATEGORIES = (
    ("images", "Imagens", IMAGE_EXT),
    ("videos", "Videos", VIDEO_EXT),
    ("audios", "Audios", AUDIO_EXT),
)
EXT_TO_CAT = {ext: key for key, _, exts in CATEGORIES for ext in exts}

# ---------------------------------------------------------------------------
# HELPERS DE UI
# ---------------------------------------------------------------------------


def border(char="-"):
    return paint("+" + char * (WIDTH - 2) + "+")


def row(content="", center=False, bold=False):
    inner = WIDTH - 4
    if len(content) > inner:
        content = "..." + content[-(inner - 3):]  # mantem o fim do caminho
    content = content.center(inner) if center else content.ljust(inner)
    return paint(f"| {content} |", bold=bold)


def fmt_int(n):
    return f"{n:,}".replace(",", ".")


def fmt_size(n):
    value = float(n)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if value < 1024 or unit == "TB":
            if unit == "B":
                return f"{int(value)} B"
            return f"{value:.2f}".replace(".", ",") + f" {unit}"
        value /= 1024


def fmt_time(seconds):
    if seconds < 60:
        return f"{seconds:.1f}s".replace(".", ",")
    m, s = divmod(int(seconds), 60)
    return f"{m}m {s:02d}s"


def banner():
    return [
        border("="),
        row(),
        row("D A T A   C O U N T", center=True, bold=True),
        row("imagens, videos e audios: quantidade e espaco", center=True),
        row(),
        border("="),
    ]


# ---------------------------------------------------------------------------
# INTERPRETACAO DO CAMINHO "SOLTO" NO TERMINAL
# ---------------------------------------------------------------------------


def _clean_token(tok):
    tok = tok.strip().strip("\"'")
    if tok.lower().startswith("file:"):
        tok = unquote(urlparse(tok).path)
        # file:///C:/pasta  ->  /C:/pasta  ->  C:/pasta
        if os.name == "nt" and re.match(r"^/[A-Za-z]:", tok):
            tok = tok[1:]
    return tok


def parse_paths(text):
    """Converte o texto colado em uma lista de Paths que existem.

    Cobre: caminho simples, entre aspas, com espacos escapados (\\ ),
    varios itens arrastados de uma vez e URIs file://.
    """
    text = text.strip()
    if not text:
        return []

    candidates = []
    whole = _clean_token(text)
    if whole:
        candidates.append([whole])  # o texto inteiro e um caminho so
    try:
        tokens = shlex.split(text, posix=(os.name != "nt"))
    except ValueError:
        tokens = text.split()
    candidates.append([_clean_token(t) for t in tokens if t.strip()])

    for toks in candidates:
        paths = [Path(t).expanduser() for t in toks if t]
        if paths and all(p.exists() for p in paths):
            seen, unique = set(), []
            for p in paths:
                key = os.path.abspath(p)
                if key not in seen:
                    seen.add(key)
                    unique.append(p)
            return unique
    return []


# ---------------------------------------------------------------------------
# LEITURA DE TECLADO / COLAGEM (detecta o "soltar" sem precisar de ENTER)
# ---------------------------------------------------------------------------

PASTE_START = "\x1b[200~"
PASTE_END = "\x1b[201~"
CSI_RE = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1bO.")
IDLE_BURST = 0.30  # segundos sem digitar apos uma "rajada" => comeca a contar


class _UnixKeys:
    def __enter__(self):
        import termios
        import tty

        self.fd = sys.stdin.fileno()
        self.old = termios.tcgetattr(self.fd)
        tty.setcbreak(self.fd)
        self.dec = codecs.getincrementaldecoder("utf-8")("ignore")
        sys.stdout.write("\x1b[?2004h")  # liga "bracketed paste"
        sys.stdout.flush()
        return self

    def __exit__(self, *exc):
        import termios

        sys.stdout.write("\x1b[?2004l")
        sys.stdout.flush()
        termios.tcsetattr(self.fd, termios.TCSADRAIN, self.old)

    def read(self, timeout):
        """Retorna str (pode ser ''), '' no timeout, None no EOF."""
        import select

        ready, _, _ = select.select([self.fd], [], [], timeout)
        if not ready:
            return ""
        data = os.read(self.fd, 65536)
        if not data:
            return None
        return self.dec.decode(data)


class _WindowsKeys:
    def __enter__(self):
        return self

    def __exit__(self, *exc):
        pass

    def read(self, timeout):
        import msvcrt

        end = time.time() + (timeout if timeout is not None else 1e9)
        while not msvcrt.kbhit():
            if time.time() >= end:
                return ""
            time.sleep(0.01)
        out = []
        while msvcrt.kbhit():
            ch = msvcrt.getwch()
            if ch in ("\x00", "\xe0"):  # tecla especial: descarta o 2o byte
                msvcrt.getwch()
                continue
            out.append(ch)
        return "".join(out)


def read_drop(prompt_lines):
    """Espera o usuario arrastar/colar um caminho (ou digitar e dar ENTER).

    Retorna o texto bruto, ou None se o usuario quiser sair (q / Ctrl+D).
    """
    for ln in prompt_lines:
        print(paint(ln))
    sys.stdout.write(paint("> "))
    sys.stdout.flush()

    # stdin nao interativo (pipe): leitura simples por linha
    if not sys.stdin.isatty():
        line = sys.stdin.readline()
        return line.strip() if line else None

    Keys = _WindowsKeys if os.name == "nt" else _UnixKeys
    buf = ""
    pending = ""      # sobra de uma sequencia ESC cortada entre duas leituras
    in_paste = False
    burst = False     # chegou muito texto de uma vez => foi colagem/arraste

    with Keys() as keys:
        while True:
            timeout = IDLE_BURST if (burst and buf.strip()) else None
            chunk = keys.read(timeout)

            if chunk is None:  # EOF
                return None

            if chunk == "":  # ficou parado depois de uma rajada de texto
                if parse_paths(buf):
                    break
                burst = False
                continue

            if len(chunk) > 2:
                burst = True

            data = pending + chunk
            pending = ""
            submit = False

            while data:
                if data.startswith(PASTE_START):
                    in_paste = True
                    data = data[len(PASTE_START):]
                    continue
                if data.startswith(PASTE_END):
                    in_paste = False
                    data = data[len(PASTE_END):]
                    submit = True  # terminou de soltar => comeca a contar
                    continue
                if data[0] == "\x1b":
                    m = CSI_RE.match(data)
                    if m:
                        data = data[m.end():]
                        continue
                    if len(data) < 8:  # pode ser o comeco de uma sequencia
                        pending = data
                        data = ""
                        continue
                    data = data[1:]
                    continue

                ch, data = data[0], data[1:]
                if ch in "\r\n":
                    if in_paste:
                        buf += " "
                    else:
                        submit = True
                elif ch in ("\x7f", "\x08"):
                    buf = buf[:-1]
                elif ch == "\x04":  # Ctrl+D
                    if not buf:
                        return None
                elif ch >= " ":
                    buf += ch

            # eco do que esta no buffer
            shown = buf if len(buf) < WIDTH - 6 else "..." + buf[-(WIDTH - 9):]
            sys.stdout.write("\r\x1b[2K" + paint("> " + shown))
            sys.stdout.flush()

            if submit:
                break

    sys.stdout.write("\n")
    sys.stdout.flush()
    return buf.strip()


# ---------------------------------------------------------------------------
# VARREDURA
# ---------------------------------------------------------------------------


class Stats:
    def __init__(self):
        # categoria -> [quantidade, bytes]
        self.cat = {key: [0, 0] for key, _, _ in CATEGORIES}
        self.media_disk = 0       # bytes realmente alocados (so Unix)
        self.files = 0
        self.total_bytes = 0
        self.folders = 0
        self.errors = 0
        self.by_ext = {}          # ext -> [quantidade, bytes]
        self.has_disk = hasattr(os.stat_result, "st_blocks")
        self.started = time.time()
        self.interrupted = False

    @property
    def media_count(self):
        return sum(c[0] for c in self.cat.values())

    @property
    def media_bytes(self):
        return sum(c[1] for c in self.cat.values())

    def add_file(self, name, st):
        self.files += 1
        self.total_bytes += st.st_size
        ext = os.path.splitext(name)[1].lower()
        key = EXT_TO_CAT.get(ext)
        if key is None:
            return
        c = self.cat[key]
        c[0] += 1
        c[1] += st.st_size
        if self.has_disk:
            self.media_disk += st.st_blocks * 512
        e = self.by_ext.setdefault(ext, [0, 0])
        e[0] += 1
        e[1] += st.st_size


def scan(paths, on_tick):
    """Percorre as pastas (sem seguir links simbolicos) atualizando Stats."""
    stats = Stats()
    last = 0.0
    stack = [str(p) for p in paths]
    try:
        while stack:
            path = stack.pop()
            try:
                if os.path.isfile(path) and not os.path.islink(path):
                    stats.add_file(os.path.basename(path), os.stat(path))
                    continue
                with os.scandir(path) as it:
                    for entry in it:
                        try:
                            if entry.is_symlink():
                                continue
                            if entry.is_dir(follow_symlinks=False):
                                stats.folders += 1
                                stack.append(entry.path)
                            elif entry.is_file(follow_symlinks=False):
                                stats.add_file(entry.name, entry.stat(follow_symlinks=False))
                        except OSError:
                            stats.errors += 1
            except OSError:
                stats.errors += 1

            now = time.time()
            if now - last >= 0.08:
                last = now
                on_tick(stats, path)
    except KeyboardInterrupt:
        stats.interrupted = True
    stats.finished = time.time()
    return stats


# ---------------------------------------------------------------------------
# PAINEL
# ---------------------------------------------------------------------------


def panel(paths, stats, current=None, final=False):
    elapsed = (getattr(stats, "finished", None) or time.time()) - stats.started
    title = "RESULTADO" if final else "CONTANDO...  (Ctrl+C para parar)"
    if final and stats.interrupted:
        title = "RESULTADO PARCIAL (interrompido)"

    lines = [border("="), row(title, center=True, bold=True), border("-")]
    label = "Analisado:" if final else "Pasta:"
    lines.append(row(label))
    for p in paths[:3]:
        lines.append(row("  " + str(p)))
    if len(paths) > 3:
        lines.append(row(f"  (+{len(paths) - 3} itens)"))
    lines.append(border("-"))
    for key, label, _ in CATEGORIES:
        count, size = stats.cat[key]
        lines.append(row(f"{label:<8}: {fmt_int(count):>9}  {fmt_size(size):>12}", bold=True))
    lines.append(border("-"))
    lines.append(row(f"{'Midia':<8}: {fmt_int(stats.media_count):>9}  {fmt_size(stats.media_bytes):>12}", bold=True))
    if stats.has_disk:
        lines.append(row(f"No disco: {'':>9}  {fmt_size(stats.media_disk):>12}"))
    lines.append(border("-"))
    lines.append(row(f"Pastas       : {fmt_int(stats.folders)}"))
    lines.append(row(f"Arquivos     : {fmt_int(stats.files)}  ({fmt_size(stats.total_bytes)})"))
    if stats.errors:
        lines.append(row(f"Sem acesso   : {fmt_int(stats.errors)}"))
    lines.append(row(f"Tempo        : {fmt_time(elapsed)}"))

    if final and stats.by_ext:
        lines.append(border("-"))
        lines.append(row("Por formato:"))
        top = sorted(stats.by_ext.items(), key=lambda kv: -kv[1][1])[:8]
        for ext, (count, size) in top:
            lines.append(row(f"  {ext:<7} {fmt_int(count):>9}  {fmt_size(size):>12}"))
        if len(stats.by_ext) > len(top):
            lines.append(row(f"  (+{len(stats.by_ext) - len(top)} outros formatos)"))
    elif not final:
        lines.append(border("-"))
        lines.append(row("Lendo: " + (current or "")))

    lines.append(border("="))
    return lines


def run_scan(paths):
    """Executa a varredura mostrando o painel ao vivo e imprime o resultado."""
    drawn = [0]

    def redraw(lines):
        if drawn[0]:
            sys.stdout.write(f"\x1b[{drawn[0]}A")
        sys.stdout.write("".join("\x1b[2K" + ln + "\n" for ln in lines))
        extra = drawn[0] - len(lines)
        if extra > 0:  # quadro novo menor: apaga as linhas que sobraram
            sys.stdout.write("\x1b[2K\n" * extra + f"\x1b[{extra}A")
        sys.stdout.flush()
        drawn[0] = len(lines)

    def on_tick(stats, current):
        if LIVE:
            redraw(panel(paths, stats, current))

    if LIVE:
        sys.stdout.write(HIDE_CURSOR)
    try:
        stats = scan(paths, on_tick)
    finally:
        if LIVE:
            sys.stdout.write(SHOW_CURSOR)

    final = panel(paths, stats, final=True)
    if LIVE:
        redraw(final)
    else:
        print("\n".join(final))
    return stats


# ---------------------------------------------------------------------------
# PROGRAMA
# ---------------------------------------------------------------------------

PROMPT = [
    "Arraste uma PASTA para esta janela - a contagem comeca na hora.",
    "(ou cole o caminho + ENTER  |  'q' para sair)",
]


def interactive():
    clear_screen()
    print("\n".join(banner()))
    print()
    while True:
        raw = read_drop(PROMPT)
        if raw is None or raw.lower() in ("q", "quit", "exit", "sair"):
            print(paint("Ate mais!"))
            return
        if not raw:
            continue

        paths = parse_paths(raw)
        if not paths:
            print(paint(f"[!] Caminho nao encontrado: {raw}"))
            print()
            continue

        print()
        run_scan(paths)
        print()


def main(argv):
    enable_ansi_on_windows()
    args = [a for a in argv if a not in ("-h", "--help")]
    if len(args) != len(argv):
        print(__doc__)
        return 0

    if args:  # modo direto: python3 data_count.py PASTA
        paths = []
        for a in args:
            p = Path(_clean_token(a)).expanduser()
            if not p.exists():
                print(f"Caminho nao encontrado: {a}", file=sys.stderr)
                return 2
            paths.append(p)
        run_scan(paths)
        return 0

    interactive()
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.stdout.write(RESET + SHOW_CURSOR + "\n")
        sys.exit(0)
