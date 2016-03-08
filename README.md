# AOSP Presubmit Hooks

This repo holds hooks that get run by repo during the upload phase.  They
perform various checks automatically such as running linters on your code.

# Config Files

## PRESUBMIT.cfg

This file controls the hooks/checks that get run when running `repo upload`.



```
[Hook Scripts]
name = script --with args

[Builtin Hooks]
foo = true

[Builtin Hooks Options]
foo = --some args
```

# Hook Developers

These are notes for people updating the pre-upload.py hook itself:

* Don't worry about namespace collisions.
