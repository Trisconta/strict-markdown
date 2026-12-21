#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" Test strict markdown generally!
"""

import sys
import os
from strict import scan_directory, MarkdownValidator, stream_latin


DEBUG = 0	# Use 1 to see all details!
SHOW_LATIN1 = False


def main():
    """ Run main script """
    res = do_script(sys.argv[1:])
    assert isinstance(res, list), "main()"
    if DEBUG > 0:
        print(f"Debug: len(res)={len(res)}")
        for idx, item in enumerate(res, 1):
            print(
                f"res #{idx}/{len(res)}: num.errs: {len(item)}, {type(item)}; "
                f"{[(type(aba), str(aba.exception)) for aba in item]}"
            )


def do_script(args):
    """ Check specific markdown files. """
    errs = []
    param = args if args else ["."]
    for path in param:
        if os.path.isdir(path):
            errs.append(do_dir(path))
            continue
        if not path.endswith((".md", ".markdown")):
            print("Ignoring:", path)
            continue
        validator = MarkdownValidator(path)
        isok = validator.validate()
        content, how = (
            validator.safe_latin1()
            if validator.has_latin1()
            else stream_latin(validator.content())
        ), "Latin1" if validator.safe_latin1() else "SafeUTF"
        if SHOW_LATIN1:
            print(
                f"{validator.safe_path()}: {how}:\n>>>\n",
                content,
                end="<<<\n\n",
                sep="",
            )
        if isok:
            continue
        print(path, validator)
        errs.append([validator.error])
    return errs


def do_dir(adir):
    """ Calls scan_directory() """
    target_dir = os.path.realpath(adir)
    print(f"Scanning {target_dir} ...")
    valid_files, error_list = scan_directory(target_dir)
    print("=" * 60)
    print(f"VALID MARKDOWN FILES (UTF-8 OK): {len(valid_files)}")
    for fname in valid_files:
        print(f"  [OK] {fname}")
    print("\n" + "=" * 60)
    print(f"ERROR LIST SUMMARY: {len(error_list)}")
    for item in error_list:
        print(f"  - File  : {item.filepath}")
        print(f"    Error : {item.exception}")
        print(f"    Cause : {item.probable_cause}\n")
    return error_list


if __name__ == "__main__":
    main()
