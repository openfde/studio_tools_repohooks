#!/usr/bin/python
# -*- coding:utf-8 -*-
# Copyright 2016 The Android Open Source Project
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Wrapper to run git-clang-format and parse its output."""

from __future__ import print_function

import os
import platform
import sys

_path = os.path.realpath(__file__ + '/../..')
if sys.path[0] != _path:
    sys.path.insert(0, _path)
del _path

import rh.git
import rh.utils


# Since we're asking git-clang-format to print a diff, all modified filenames
# that have formatting errors are printed with this prefix.
DIFF_MARKER_PREFIX = '+++ b/'


def get_host_os():
    """Gets the host OS name.

    This returns a string in a format usable to get the correct prebuilt tool
    path."""
    system = platform.system()
    if 'Darwin' in system or 'Macintosh' in system:
        return 'darwin-x86'
    else:
        return 'linux-x86'


def get_clang_binary_path():
    """Gets the path of the prebuilt clang binaries."""
    return os.path.join(rh.git.find_repo_root(), 'prebuilts/clang/host',
                        get_host_os(), 'clang-stable/bin')


def get_git_clang_format_path():
    """Gets the path of the git-clang-format script."""
    # TODO(b/31227107): Move this path once git-clang-format is in the stable
    # location.
    return os.path.join(
        rh.git.find_repo_root(),
        'external/clang/tools/clang-format/git-clang-format')


def main(argv):
    """The main entry."""

    cmd = [get_git_clang_format_path(), '--binary',
           os.path.join(get_clang_binary_path(), 'clang-format')] + argv

    stdout = rh.utils.run_command(cmd + ['--diff'], capture_output=True).output
    if stdout.rstrip('\n') == 'no modified files to format':
        # This is always printed when only files that clang-format does not
        # understand were modified.
        return 0

    diff_filenames = []
    for line in stdout.splitlines():
        if line.startswith(DIFF_MARKER_PREFIX):
            diff_filenames.append(line[len(DIFF_MARKER_PREFIX):].rstrip())

    if diff_filenames:
        print('The following files have formatting errors:\n')
        for filename in diff_filenames:
            print('\t%s' % filename)
        print()
        print('You can run `%s` to fix this' % ' '.join(cmd))
        return 1

    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
