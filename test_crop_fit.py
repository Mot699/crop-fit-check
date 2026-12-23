import unittest
from crop_fit import axis, plan, numbers


class CropFitTest(unittest.TestCase):
    def test_all_small_intervals_against_exhaustive_search(self):
        for n in range(2, 32, 2):
            for length in range(2, n+1, 2):
                for start in range(n):
                    for end in range(start+1, n+1):
                        ok = [x for x in range(0, n-length+1, 2)
                              if x <= start and x+length >= end]
                        expected = min(ok, key=lambda x: (abs(2*x+length-n), x),
                                       default=None)
                        self.assertEqual(axis(n, length, start, end), expected)

    def test_screen(self):
        p = plan((1920,1080), (18,32), [(600,100,60,40),(1100,600,90,80)])
        self.assertEqual(p['filter'], 'crop=594:1056:600:12')

    def test_conflict(self):
        p = plan((1920,1080), (9,16), [(100,300,300,400),(1500,300,300,400)])
        self.assertEqual(p['decision'], 'separate')
        self.assertIsNone(p['filter'])
        self.assertEqual(p['individual_filters'],
                         ['crop=594:1056:100:12','crop=594:1056:1206:12'])

    def test_odd_origin_would_cut_a_pixel(self):
        p = plan((1200,600), (1,1), [(1,0,600,600)])
        self.assertEqual(p['decision'], 'relayout')
        self.assertEqual(p['individual_filters'], [None])

    def test_edges(self):
        for box in [(0,0,1,1),(1919,1079,1,1)]:
            self.assertEqual(plan((1920,1080),(9,16),[box])['decision'], 'fit')
        self.assertEqual(plan((1920,1080),(16,9),[(0,0,1920,1080)])['filter'],
                         'crop=1920:1080:0:0')

    def test_reject_bad_geometry(self):
        for box in [(2,0,3,4),(1,1,0,1),(-1,1,1,1)]:
            with self.assertRaises(ValueError):
                plan((4,4), (1,1), [box])
        for target in [(0,1),(9,16)]:
            with self.assertRaises(ValueError):
                plan((4,4),target,[(0,0,1,1)])
        for invalid in ['1x-2','3x1.5','1x','2x2x2','44x1000000']:
            with self.assertRaises(ValueError):
                numbers(invalid,'x',2)


if __name__ == '__main__':
    unittest.main()
