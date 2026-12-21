""" Strict markdown!
"""

from dataclasses import dataclass
from pathlib import Path


@dataclass
class MarkdownError:
    filepath: Path
    exception: UnicodeDecodeError
    probable_cause: str


class SupportedDeviations:
    """ Generic deviations. """
    tolerate_iso8859_1 = True


class MarkdownValidator(SupportedDeviations):
    """Validates a single Markdown file for strict UTF-8 encoding."""
    def __init__(self, filepath: Path):
        path = (
            Path(filepath) if isinstance(filepath, str) else filepath
        )
        assert isinstance(path, Path), f"Got: {type(path)} instead of Path"
        self.filepath = path
        self.is_valid: bool = False
        self.error: MarkdownError | None = None
        assert self.tolerate_iso8859_1 in (False, True), "Invalid ISO-8859-1 tolerate flag"
        self._raw = None

    def safe_path(self) -> str:
        name = str(self.filepath.resolve())
        return name if name else "?"

    def has_latin1(self) -> bool:
        return self._raw[1] is not None

    def safe_latin1(self) -> str:
        assert self._raw is not None, f"{self.filepath}: bogus"
        astr = self._raw[1]
        return "" if astr is None else astr

    def content(self):
        return self._raw[0]

    def _diagnose_cause(self, exc: UnicodeDecodeError) -> str:
        bad_bytes = exc.object[exc.start : exc.end]
        if exc.start == 0 and bad_bytes in (b"\xff", b"\xfe"):
            return "File is likely UTF-16 encoded (starts with UTF-16 BOM)."
        try:
            latin1_char = bad_bytes.decode("latin-1")
            safe_char = ascii(latin1_char)
            return (
                f"Likely ISO-8859-1 / Windows-1252 encoding. "
                f"Byte {bad_bytes!r} maps to {safe_char} in Latin-1."
            )
        except Exception:
            return f"Corrupted binary byte or unknown encoding ({bad_bytes!r})."

    def __str__(self) -> str:
        return str(self.filepath)

    def __repr__(self) -> str:
        return repr(str(self.filepath))

    def validate(self) -> bool:
        """ Validate markdown file content. """
        raw_data = self.filepath.read_bytes()
        try:
            self._raw = (raw_data.decode("utf-8"), None)
            self.is_valid = True
        except UnicodeDecodeError as exc:
            if self.tolerate_iso8859_1 and is_likely_latin1_text(raw_data):
                data = raw_data.decode("ISO-8859-1")
                self._raw = (data, stream_latin(data))
                self.is_valid = True
            else:
                self.is_valid = False
                cause = self._diagnose_cause(exc)
                self.error = MarkdownError(
                    filepath=self.filepath,
                    exception=exc,
                    probable_cause=cause,
                )
        return self.is_valid


def scan_directory(root_dir: str = ".") -> tuple[list[Path], list[MarkdownError]]:
    """ Returns a pair of valid files and an error list.
    """
    valid_files: list[Path] = []
    error_list: list[MarkdownError] = []
    for md_file in sorted(Path(root_dir).rglob("*.md")):
        if ".git" in md_file.parts:
            continue
        validator = MarkdownValidator(md_file)
        if validator.validate():
            valid_files.append(md_file)
        elif validator.error:
            error_list.append(validator.error)
            print(f"[ERROR] {md_file}:")
            print(f"  {type(validator.error.exception).__name__}: {validator.error.exception}\n")
    return valid_files, error_list


def is_likely_latin1_text(data: bytes) -> bool:
    """ Reject null bytes and C1 control characters commonly found in binary files """
    return not any(b == 0x00 or b == 0x7F or (0x80 < b <= 0x9F) for b in data)


def stream_latin(data, replaced="."):
    assert isinstance(data, str), "stream_latin()"
    lines = data.splitlines()
    res = []
    for line in lines:
        strs = [
            achr if ' ' <= achr <= '~' else replaced
            for achr in line
        ]
        res.append(''.join(strs))
    return '\n'.join(res) + '\n'
