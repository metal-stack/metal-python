# coding: utf-8

import os
import tempfile
import unittest

from metal_python.api_client import ApiClient


class FakeResponse(object):
    def __init__(self, data, content_disposition=None):
        self.data = data
        self._content_disposition = content_disposition

    def getheader(self, name, default=None):
        if name == "Content-Disposition":
            return self._content_disposition
        return default


class TestDeserializeFile(unittest.TestCase):
    """The filename from Content-Disposition must not escape the temp dir."""

    def setUp(self):
        self.client = ApiClient()

    def _deserialize(self, content_disposition):
        resp = FakeResponse(b"payload", content_disposition)
        return self.client._ApiClient__deserialize_file(resp)

    def test_plain_filename_stays_in_temp_dir(self):
        path = self._deserialize('attachment; filename="firmware.bin"')
        self.addCleanup(os.remove, path)
        self.assertEqual(os.path.basename(path), "firmware.bin")
        self.assertTrue(os.path.realpath(path).startswith(
            os.path.realpath(tempfile.gettempdir()) + os.sep))
        with open(path, "rb") as f:
            self.assertEqual(f.read(), b"payload")

    def test_path_traversal_filename_is_sanitized(self):
        path = self._deserialize('attachment; filename="../../../../etc/metal_python_poc.sh"')
        self.addCleanup(os.remove, path)
        self.assertEqual(os.path.basename(path), "metal_python_poc.sh")
        self.assertTrue(os.path.realpath(path).startswith(
            os.path.realpath(tempfile.gettempdir()) + os.sep))

    def test_no_content_disposition_uses_tmp_name(self):
        path = self._deserialize(None)
        self.addCleanup(os.remove, path)
        self.assertTrue(os.path.realpath(path).startswith(
            os.path.realpath(tempfile.gettempdir()) + os.sep))


if __name__ == '__main__':
    unittest.main()
