""" smarkdown package (Syntatic Markdown)

(c)2026  Henrique Moreira	www.declaratived.com/
"""

from .strict import (
    MarkdownError,
    MarkdownValidator,
    scan_directory,
    stream_latin,
)

__version__ = "0.1.1"

__author__ = "Henrique Moreira"

__all__ = [
    'MarkdownError',
    'MarkdownValidator',
    'scan_directory',
    'stream_latin',
]
