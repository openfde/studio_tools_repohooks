# Copyright (c) 2011 The Chromium OS Authors. All rights reserved.
# Use of this source code is governed by a BSD-style license that can be
# found in the LICENSE file.

"""Common errors thrown when repo presubmit checks fail."""

from __future__ import print_function

import os
import sys

_path = os.path.realpath(__file__ + '/../..')
if sys.path[0] != _path:
    sys.path.insert(0, _path)
del _path


class HookResult(object):
    """A single hook result."""

    def __init__(self, hook, project, commit, error, files=()):
        self.hook = hook
        self.project = project
        self.commit = commit
        self.error = error
        self.files = files

    def __bool__(self):
        return bool(self.error)

    def __nonzero__(self):
        """Python 2/3 glue."""
        return self.__bool__()


class HookCommandResult(HookResult):
    """A single hook result based on a CommandResult."""

    def __init__(self, project, commit, result, files=()):
        hook = os.path.basename(result.cmd[0])
        HookResult.__init__(self, hook, project, commit,
                            result.error if result.error else result.output,
                            files=files)
        self.result = result

    def __bool__(self):
        return self.result.returncode not in (None, 0)
