import unittest

import bugcheck


class BugCheckTest(unittest.TestCase):

  def testEverything(self):
    messages_to_results = [
        ('good line\nBUG=1929\nTEST=test\n\n', True),
        ('bad format\nBUG:1929\nTEST=test\n\n', False),
        ('very simple\nBUG=123', True),
        ('buganizer bug\nBUG=b/28', True),
        ('BUGANIZER bug\nBUG=B/81', True),
        ('None allowed\n\nBUG=None\nyup', True),
        ('none allowed\nBUG=none\n\nyup', True),
        ('more than one bug\nBUG=12312,321312,23131', True),
        ('buganizer BUGS\nBUG=b/12312, B/321312, b/23131', True)
    ]
    for message, result in messages_to_results:
      self.assertEqual(bugcheck.main(['', message]) == 0, result)


if __name__ == '__main__':
  unittest.main()
