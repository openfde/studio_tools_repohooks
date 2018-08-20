#!/usr/bin/env python
#
# Copyright (c) 2018 Google Inc. All rights reserved.
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are
# met:
#
#    * Redistributions of source code must retain the above copyright
# notice, this list of conditions and the following disclaimer.
#    * Redistributions in binary form must reproduce the above
# copyright notice, this list of conditions and the following disclaimer
# in the documentation and/or other materials provided with the
# distribution.
#    * Neither the name of Google Inc. nor the names of its
# contributors may be used to endorse or promote products derived from
# this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS
# "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT
# LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR
# A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT
# OWNER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT
# LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE,
# DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY
# THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT
# (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE
# OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

"""Validate TEST_MAPPING files.

The goal of this script is to validate the format of TEST_MAPPING files:
1. It must be a valid json file.
2. Each test group must have a list of test that containing name and options.
3. Each import must have only one key `path` and one value for the path to
   import TEST_MAPPING files.
"""

import json
import os
import sys

IMPORTS = 'imports'
NAME = 'name'
OPTIONS = 'options'
PATH = 'path'


class MalFormattedTestMapping(Exception):
    """Exception to raise when detecting a malformatted TEST_MAPPING file.
    """


def _validate_import(entry, test_mapping_file):
    """Validate an import setting.

    Args:
        entry: A dictionary of an import setting.
        test_mapping_file: Path to the TEST_MAPPING file to be validated.

    Raises:
        MalFormattedTestMapping: if the import setting is invalid.
    """
    if len(entry) != 1:
        raise MalFormattedTestMapping(
            'Invalid import config in test mapping file %s. each import can '
            'only have one `path` setting. Failed entry: %s' %
            (test_mapping_file, entry))
    if entry.keys()[0] != PATH:
        raise MalFormattedTestMapping(
            'Invalid import config in test mapping file %s. import can only '
            'have one `path` setting. Failed entry: %s' %
            (test_mapping_file, entry))


def _validate_test(test, test_mapping_file):
    """Validate a test declaration.

    Args:
        entry: A dictionary of a test declaration.
        test_mapping_file: Path to the TEST_MAPPING file to be validated.

    Raises:
        MalFormattedTestMapping: if the a test declaration is invalid.
    """
    if NAME not in test:
        raise MalFormattedTestMapping(
            'Invalid test config in test mapping file %s. test config must '
            'a `name` setting. Failed test config: %s' %
            (test_mapping_file, test))
    if OPTIONS in test:
        for option in test[OPTIONS]:
            if len(option) != 1:
                raise MalFormattedTestMapping(
                    'Invalid option setting in test mapping file %s. each '
                    'option setting can only have one key-val setting. Failed '
                    'entry: %s' % (test_mapping_file, option))


def process_file(test_mapping_file):
    """Process a TEST_MAPPING file."""
    try:
        with open(test_mapping_file) as file_obj:
            test_mapping = json.load(file_obj)
        for test_group, entries in test_mapping.items():
            if not isinstance(entries, list):
                raise MalFormattedTestMapping(
                    'Invalid test mapping file: %s. Value of group `%s` must '
                    'be a list.' % (test_mapping_file, test_group))
            if test_group == IMPORTS:
                for entry in entries:
                    _validate_import(entry, test_mapping_file)
            else:
                for test in entries:
                    _validate_test(test, test_mapping_file)
    except ValueError as e:
        # The file is not a valid JSON file.
        raise MalFormattedTestMapping(
            'Failed to parse JSON file %s, error: %s' % (test_mapping_file, e))


def main():
    project_dir = sys.argv[1]
    filenames = sys.argv[2:]
    for filename in filenames:
        process_file(os.path.join(project_dir, filename))


if __name__ == '__main__':
    main()
