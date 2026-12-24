#!/usr/bin/env python3
"""List added lines that are wider than the line-length limit. Changes nothing.

Run it inside the repository under review. The limit is 120 columns, 100 for Rust;
pass the numbers the project configures, the last matching one wins:

  python3 long_lines.py --limit '*.py=110' --limit 'web/*=100'

It checks staged, unstaged and untracked changes. For another range pass:

  --range main...HEAD                               the commits of a branch
  --range "$(git hash-object -t tree /dev/null)"    whole files, not only changes

Paths are git pathspecs from the repository root, such as 'web/*.vue' or
'*.go' ':!*.pb.go'. Without them it checks Go, Rust, JavaScript, TypeScript,
Python and PHP files.
"""

import argparse
import fnmatch
import re
import subprocess
import sys
from pathlib import Path

DEFAULT_LIMITS = [("*", 120), ("*.rs", 100)]
CODE_FILES = [
    "*.go", "*.rs", "*.py", "*.php",
    "*.js", "*.mjs", "*.cjs", "*.jsx", "*.ts", "*.mts", "*.cts", "*.tsx",
]
HUNK = re.compile(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@")


def git(root, *args):
    result = subprocess.run(["git", "-C", root, *args], stdout=subprocess.PIPE)
    if result.returncode:
        sys.exit(result.returncode)

    return result.stdout.decode("utf-8", "replace")


def changed_lines(root, revisions, paths):
    diff = git(
        root, "-c", "core.quotePath=false", "diff", "--no-color", "--no-ext-diff", "--no-textconv",
        "--src-prefix=a/", "--dst-prefix=b/", "--unified=0", "--inter-hunk-context=0", revisions, "--", *paths,
    )
    path, number, left_in_hunk = "", 0, 0
    for line in diff.split("\n"):
        if left_in_hunk and line.startswith("+"):
            yield path, number, line[1:]
            number += 1
            left_in_hunk -= 1
        elif line.startswith("+++ b/"):
            path = line[len("+++ b/"):].rstrip("\t")
        elif hunk := HUNK.match(line):
            number, left_in_hunk = int(hunk[1]), int(hunk[2] or 1)


def untracked_lines(root, paths):
    names = git(root, "ls-files", "--others", "--exclude-standard", "-z", "--", *paths)
    for name in names.split("\0"):
        file = Path(root, name)
        if name and file.is_file():
            for number, line in enumerate(file.read_text("utf-8", "replace").split("\n"), 1):
                yield name, number, line


def limit_option(value):
    glob, _, columns = value.rpartition("=")

    return glob or "*", int(columns)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--limit", action="append", type=limit_option, default=[], metavar="[GLOB=]COLUMNS")
    parser.add_argument("--tab", type=int, default=4, help="columns per tab, 4 by default")
    parser.add_argument("--range", default="HEAD", dest="revisions", help="argument for git diff, HEAD by default")
    parser.add_argument("paths", nargs="*", default=CODE_FILES)
    args = parser.parse_args()

    root = git(".", "rev-parse", "--show-toplevel").strip()
    lines = list(changed_lines(root, args.revisions, args.paths))
    if ".." not in args.revisions:
        lines += untracked_lines(root, args.paths)

    limits = DEFAULT_LIMITS + args.limit
    too_long = 0
    for path, number, line in lines:
        width = len(line.rstrip("\r").expandtabs(args.tab))
        limit = next(columns for glob, columns in reversed(limits) if fnmatch.fnmatchcase(path, glob))
        if width > limit:
            too_long += 1
            print(f"{path}:{number}: {width}/{limit}  {line.strip()[:80]}")

    files = len({path for path, _, _ in lines})
    print(f"{too_long} of {len(lines)} added lines in {files} files are over the limit")


if __name__ == "__main__":
    main()
