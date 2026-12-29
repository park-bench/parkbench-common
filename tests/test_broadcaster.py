"""Tests for issuing broadcasts without mounting a ramdisk."""

import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from parkbenchcommon import broadcaster


class BroadcasterTest(unittest.TestCase):

    def test_issue_replaces_only_broadcasts_with_the_same_name(self):
        with patch.object(broadcaster.daemonhelper, 'create_directories'), \
                patch.object(broadcaster.ramdisk.Ramdisk, 'mount'):
            sender = broadcaster.Broadcaster('program', 'reload', 1000, 1000)

        with tempfile.TemporaryDirectory() as directory:
            sender.broadcast_path = directory
            old = {
                'reload---2020-10-29T12:00:00---' + 'a' * 32,
                'reload---2020-10-29T12:01:00---' + 'b' * 32,
            }
            keep = {
                'reload-all---2020-10-29T12:00:00---' + 'c' * 32,
                'status---2020-10-29T12:00:00---' + 'd' * 32,
                'reload---incomplete',
            }
            for filename in old | keep:
                Path(directory, filename).touch()

            sender.issue()

            remaining = {path.name for path in Path(directory).iterdir()}
            self.assertEqual(remaining & (old | keep), keep)
            new = remaining - keep
            self.assertEqual(len(new), 1)
            self.assertTrue(new.pop().startswith('reload---'))
