#!/usr/bin/python3

"""Script that checks for files that should be managed in AOSP

Typical usage would be :
- Add a file named DEVELOPED_IN_AOSP to a repo
- List regexps of files to be checked for AOSP development
    e.g. core/java/android/net/.*
- Add a call to this script in PREUPLOAD.cfg for the reop
    e.g. aosp_hook = ${REPO_ROOT}/tools/repo_hooks/tools/ensure_aosp.py \
                      ${PREUPLOAD_COMMIT} DEVELOPED_IN_AOSP

If this is already in place, just add regexps to the file containing the
list of regexps to be checked.
"""

from __future__ import print_function

import re
import subprocess
import sys

# Names of flags recognized by this tool.
FLAGS = ["--warn-only"]

# Remotes for AOSP branches are called this
AOSP_REMOTE = "aosp"

AOSP_COMMIT_TAG_REGEX = "AOSP-Change:"
AOSP_COMMIT_LINK_REGEX = "aosp/\\d+"
AOSP_INFEASIBLE_REGEX = "Infeasible[ ]?\\S+"

COMMENT_LINE_REGEXP = "^($|#.*)"

ERROR_MESSAGE = """
The source of truth for the following files is AOSP.

{files}

If you are uploading something to a non-AOSP branch first, please provide a
link in your commit message to the corresponding patch in AOSP. The link
should be formatted as follows:

  AOSP-Change: aosp/<patch number>

If it's infeasible for the change to be included in AOSP (for example, if a
change contains confidential or security-sensitive information), please state
that it's infeasible and provide reasoning as follows:

  AOSP-Change: Infeasible <your reasoning here>
"""

def main(sha, patterns):
    """Checks whether a patch is in AOSP or touches specified files

    This is meant to check that files maintained in AOSP are only
    touched in AOSP. If the patch with the passed sha is in AOSP
    then this returns 0 immediately. Otherwise, it will list files
    touched by this patch against the list of regexps passed as an
    argument, and will return 1 (to stop upload) if any of the
    touched files matches any of the regexps, 0 otherwise.

    Args :
      sha (string) : sha of the patch to check.
      patterns (regexp array) : list of regexps for files to check.

    Returns :
      0 if the patch is in AOSP or doesn't touch any matching file.
      1 otherwise.

    """
    if _is_in_aosp():
        return 0

    matching_files = _matching_files(sha, patterns)

    if not matching_files:
        return 0

    # git show <sha> --no-notes -s
    # Returns the commit message alone. --no-notes avoids printing
    # notes attached to the patch if any (see git-notes).
    commit_msg = (subprocess.check_output(["git", "show", sha,
                                           "--no-notes", "-s"])
                  .decode('utf8'))

    for commit_line in commit_msg.splitlines():
        if re.search(AOSP_COMMIT_TAG_REGEX, commit_line, re.IGNORECASE):
            if _contains_commit_tag(commit_line):
                return 0

    print(ERROR_MESSAGE.format(files="\n".join(matching_files)))
    return 1

def _is_in_aosp():
    remote = subprocess.check_output(["git", "remote", "show"]).rstrip()
    return remote == AOSP_REMOTE

def _matching_files(sha, patterns):
    files_list = (subprocess.check_output(["git", "show", sha,
                                           "--name-only", "--pretty=format:"])
                  .decode('utf8'))
    # Filter for empty strings
    files_list = [line for line in files_list.split("\n") if line]

    # Return the list of all files that match any regexp.
    return [f for f in files_list if _any_match(f, patterns)]

def _any_match(f, patterns):
    return any(re.search(pattern, f) for pattern in patterns)

def _contains_commit_tag(aosp_line):
    if re.search(AOSP_COMMIT_LINK_REGEX, aosp_line):
        return True

    if re.search(AOSP_INFEASIBLE_REGEX, aosp_line, re.IGNORECASE):
        return True

    return False

def _is_comment(line):
    return re.match(COMMENT_LINE_REGEXP, line.strip())

def _read_regexps(f):
    # Read one regexp per line, eating the new line, except for comment lines
    return [re.compile(line.rstrip("\n")) for line in open(f)
            if not _is_comment(line)]

# Parses args manually, because the libs in use in AOSP otherwise
# require complex syntax describing exhaustively all args (not just
# flags), resulting in much more complex code.
def _get_args():
    flags = {}
    arguments = []
    for arg in sys.argv[1:]:
        if any(arg == flag for flag in FLAGS):
            flags[arg] = True
        else:
            arguments.append(arg)
    return (flags, arguments)

if __name__ == '__main__':
    (main_flags, (commit_sha, regexp_file)) = _get_args()
    result = main(commit_sha, _read_regexps(regexp_file))
    if "--warn-only" in main_flags:
        sys.exit(0)
    else:
        sys.exit(result)
