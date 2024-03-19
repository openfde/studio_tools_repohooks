#!/usr/bin/env python3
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

"""Wrapper to run pylint with the right settings."""

import argparse
import errno
import os
import shutil
import sys
import subprocess

from typing import Dict
from typing import Optional
from typing import List

assert (sys.version_info.major, sys.version_info.minor) >= (3, 6), (
    f'Python 3.6 or newer is required; found {sys.version}')


DEFAULT_PYLINTRC_PATH = os.path.join(
    os.path.dirname(os.path.realpath(__file__)), 'pylintrc')


def is_pylint3(pylint):
    """See whether |pylint| supports Python 3."""
    # Make sure pylint is using Python 3.
    result = subprocess.run([pylint, '--version'], stdout=subprocess.PIPE,
                            check=True)
    if b'Python 3' not in result.stdout:
        print(f'{__file__}: unable to locate a Python 3 version of pylint; '
              'Python 3 support cannot be guaranteed', file=sys.stderr)
        return False

    return True


def find_pylint3():
    """Figure out the name of the pylint tool for Python 3.

    It keeps changing with Python 2->3 migrations.  Fun.
    """
    # Prefer pylint3 as that's what we want.
    if shutil.which('pylint3'):
        return 'pylint3'

    # If there's no pylint, give up.
    if not shutil.which('pylint'):
        print(f'{__file__}: unable to locate pylint; please install:\n'
              'sudo apt-get install pylint', file=sys.stderr)
        sys.exit(1)

    return 'pylint'

def run_lint(pylint: str, unknown: Optional[List[str]],
             files: Optional[List[str]], init_hook: str,
             pylintrc: Optional[str] = None) -> bool:
    """Run lint command.

    Upon error the stdout from pylint will be dumped to stdout and
    False will be returned.
    """
    cmd = [pylint]

    if not files:
        # No files to analyze for this pylintrc file
        return True

    if pylintrc:
        cmd += ['--rcfile', pylintrc]

    files.sort()
    cmd += unknown + files

    if init_hook:
        cmd += ['--init-hook', init_hook]

    try:
        result = subprocess.run(cmd, stdout=subprocess.PIPE, text=True,
                                check=False)
        if result.returncode != 0:
            print(f'{__file__}: Using pylintrc: {pylintrc}')
            print(result.stdout)
            return False
    except OSError as e:
        if e.errno == errno.ENOENT:
            print(f'{__file__}: unable to run `{cmd[0]}`: {e}',
                  file=sys.stderr)
            print(f'{__file__}: Try installing pylint: sudo apt-get install '
                  f'{os.path.basename(cmd[0])}', file=sys.stderr)
            return False

        raise
    return True

def map_pyfiles_to_pylintrc(no_rcfile: bool,
                            files: List[str]) -> Dict[str, List[str]]:
    """ Map all python files to a pylintrc file

        Generate dictionary with pylintrc-file dirnames (including trailing /)
        as key containing sets with corresponding python files."""

    pylintrc_map = {}
    if not no_rcfile:
        # We assume pylint is running in the top directory of the project,
        # so load the pylintrc file from there if it is available.
        pylintrc = os.path.abspath('pylintrc')
        if not os.path.exists(pylintrc):
            pylintrc = DEFAULT_PYLINTRC_PATH
            # Using the default pylint file is a special case, add current dir.
            key = os.path.abspath(".") + os.sep
            pylintrc_map[key] = set()
            # If we pass a non-existent rcfile to pylint, it'll happily ignore
            # it.
            assert os.path.exists(pylintrc), f'Could not find {pylintrc}'

        # Find all pylintrc files, store the path. The path must end with '/'
        # to make sure that string compare can be used to compare with full
        # path to python files later.
        for root, _, walk_files in os.walk('.'):
            for name in walk_files:
                if name == 'pylintrc':
                    key = os.path.abspath(root) + os.sep
                    pylintrc_map[key] = set()

    # List of directories where pylintrc files are stored, most
    # specific path first.
    rc_dir_names = sorted(pylintrc_map.keys(), key=lambda x: x.count(os.sep),
                          reverse=True)
    # Map all python files to a pylintrc file.
    for f in files:
        f_full = os.path.abspath(f)
        found = False
        for rc_dir in rc_dir_names:
            if rc_dir in f_full:
                pylintrc_map[rc_dir].add(f)
                found = True
                break
        assert found, f'Failed to map file {f} to a pylintrc file.'

    return pylintrc_map

def get_parser():
    """Return a command line parser."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--init-hook', help='Init hook commands to run.')
    parser.add_argument('--py3', action='store_true',
                        help='Force Python 3 mode')
    parser.add_argument('--executable-path',
                        help='The path of the pylint executable.')
    parser.add_argument('--no-rcfile',
                        help='Specify to use the executable\'s default '
                        'configuration.',
                        action='store_true')
    parser.add_argument('files', nargs='+')
    return parser

def main(argv):
    """The main entry."""
    parser = get_parser()
    opts, unknown = parser.parse_known_args(argv)
    return_code = 0

    pylint = opts.executable_path
    if pylint is None:
        if opts.py3:
            pylint = find_pylint3()
        else:
            pylint = 'pylint'

    # Make sure pylint is using Python 3.
    if opts.py3:
        is_pylint3(pylint)

    pylintrc_map = map_pyfiles_to_pylintrc(opts.no_rcfile, opts.files)
    if not opts.no_rcfile:
        first = True
        for rc_dir in sorted(pylintrc_map.keys()):
            pylintrc = os.path.join(rc_dir, 'pylintrc')
            if first:
                first = False
                assert os.path.abspath(rc_dir) == os.path.abspath('.'), (
                    f'{__file__}: pylintrc in top dir not first in list')
                if not os.path.exists(pylintrc):
                    pylintrc = DEFAULT_PYLINTRC_PATH
            if not run_lint(pylint, unknown, list(pylintrc_map[rc_dir]),
                            opts.init_hook, pylintrc):
                return_code = 1
    # Not using rc files, pylint default behaviour.
    elif not run_lint(pylint, unknown, opts.files, opts.init_hook):
        return_code = 1

    return return_code

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
