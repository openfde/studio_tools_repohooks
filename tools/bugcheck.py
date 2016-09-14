#!/usr/bin/python
"""Preupload check for the BUG= line in the commit message."""

import re
import sys


def main(argv):
  """Check the commit message for a 'BUG' line."""
  if len(argv) != 2:
    print 'Unexpected number of arguments for BUG check: %s' % sys.argv
    return 1

  commit_message = argv[1]

  bug_re = r'\nBUG=([Nn]one|(b/|B/)?\d+)'
  check_re = re.compile(bug_re)

  if check_re.search(commit_message):
    return 0

  print 'Commit message is missing a BUG= line. It must match:\n%s' % bug_re
  return 2


if __name__ == '__main__':
  sys.exit(main(sys.argv))
