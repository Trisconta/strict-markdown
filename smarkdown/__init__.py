""" smarkdown package (Syntatic Markdown)

(c)2026  Henrique Moreira	www.declaratived.com/
"""

from .strict import MarkdownError, MarkdownValidator, scan_directory

__all__ = [
    'MarkdownError',
    'MarkdownValidator',
    'scan_directory',
]
