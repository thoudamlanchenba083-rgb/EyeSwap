from decimal import Decimal as D
from types import SimpleNamespace

from django.test import SimpleTestCase

from .engine import match


def pair(sph, cyl='0', axis=None, add=None):
    eye = SimpleNamespace(sph=D(sph), cyl=D(cyl), axis=axis, add=D(add) if add else None)
    return {'R': eye, 'L': eye}


class MatchTest(SimpleTestCase):
    def test_exact_and_close(self):
        self.assertEqual(match(pair('2.5'), pair('2.5'), False), (0, 'Exact'))
        self.assertEqual(match(pair('2.5'), pair('2.75'), False), (D('0.5'), 'Close'))

    def test_out_of_tolerance(self):
        self.assertIsNone(match(pair('2.5'), pair('3'), False))
        self.assertIsNone(match(pair('2.5'), pair('-2.5'), False))

    def test_axis_wraps_around(self):
        self.assertIsNotNone(match(pair('1', '-1', 175), pair('1', '-1', 5), False))
        self.assertIsNone(match(pair('1', '-1', 90), pair('1', '-1', 110), False))

    def test_add_must_match_for_multifocal(self):
        self.assertIsNone(match(pair('1', add='2'), pair('1', add='1.5'), True))
        self.assertIsNone(match(pair('1'), pair('1', add='1.5'), True))
