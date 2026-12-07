# coding: utf-8

from __future__ import absolute_import

import inspect
import random
import unittest

from metal_python.driver import Driver


class TestDriverSaltGeneration(unittest.TestCase):

    def test_salt_uses_csprng(self):
        src = inspect.getsource(Driver.random_string)
        self.assertIn('secrets.choice', src)
        self.assertNotIn('random.choice', src)

    def test_salt_not_reproducible_by_seeding_random(self):
        random.seed(1337)
        first = [Driver.random_string() for _ in range(3)]

        random.seed(1337)
        second = [Driver.random_string() for _ in range(3)]

        self.assertNotEqual(first, second)

    def test_salt_length_and_alphabet(self):
        for _ in range(10):
            salt = Driver.random_string()
            self.assertEqual(len(salt), 24)
            self.assertTrue(all(c in Driver.SALT_LETTERS for c in salt))

    def test_salt_uniqueness(self):
        salts = {Driver.random_string() for _ in range(100)}
        self.assertEqual(len(salts), 100)


if __name__ == '__main__':
    unittest.main()
