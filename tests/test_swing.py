"""Run from the repository root: python -m unittest discover tests"""
import importlib.util
import json
import math
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

from PIL import Image, ImageChops

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/golf-p-positions/scripts/swing.py'
spec = importlib.util.spec_from_file_location('swing', SCRIPT)
swing = importlib.util.module_from_spec(spec)
spec.loader.exec_module(swing)

SIZE = (300, 400)
BOUNDS = (0, 0, *SIZE)


def line(angle, length=100, centre=(150, 200)):
    """A line at an image tilt in degrees, clockwise from vertical."""
    dx, dy = math.sin(math.radians(angle)) * length / 2, -math.cos(math.radians(angle)) * length / 2
    return (centre[0] - dx, centre[1] - dy), (centre[0] + dx, centre[1] + dy)


def mirror(points):
    return tuple((SIZE[0] - x, y) for x, y in points)


def marks():
    """Valid marks: long lines, the clubface 10 degrees away from the reference on the open side."""
    def entry(reference_angle, face_angle):
        heel, toe = line(face_angle, 120)
        start, end = line(reference_angle, 160)
        return {'clubface': {'heel': list(heel), 'toe': list(toe)}, 'reference': {'start': list(start), 'end': list(end)}}
    return {'handedness': 'right', 'view': 'down_the_line', 'positions': {
        'P2': entry(30, 20), 'P4': entry(-40, -30),
        'P6': {'status': 'unreadable', 'reason': 'Clubhead hidden behind the forearm'}}}


class Geometry(unittest.TestCase):
    def test_tilt_is_clockwise_from_vertical_and_ignores_direction(self):
        self.assertAlmostEqual(swing.tilt(((0, 10), (0, 0))), 0)
        self.assertAlmostEqual(swing.tilt(((0, 10), (10, 0))), 45)
        self.assertAlmostEqual(swing.tilt(((10, 0), (0, 10))), 45)
        self.assertAlmostEqual(swing.tilt(((10, 10), (0, 0))), -45)

    def test_line_error_shrinks_as_lines_get_longer(self):
        self.assertAlmostEqual(swing.line_error(((0, 0), (25, 0)), 1), 3.24, places=2)
        self.assertLess(swing.line_error(((0, 0), (60, 0)), 1), 1.4)


class Classify(unittest.TestCase):
    def test_verdicts_need_the_whole_error_range_on_one_side(self):
        cases = [(0, 1, 'neutral'), (2, 1, 'neutral'), (-2, 1, 'neutral'), (2.5, 1, 'too_close_to_call'),
                 (3.5, 1, 'too_close_to_call'), (4, 1, 'too_close_to_call'), (4.5, 1, 'open'), (-4.5, 1, 'closed'),
                 (0, 3.2, 'too_close_to_call')]
        for deviation, uncertainty, expected in cases:
            self.assertEqual(swing.classify(deviation, uncertainty, 3), expected, (deviation, uncertainty))

    def test_tolerance_changes_the_neutral_band(self):
        self.assertEqual(swing.classify(5, .5, 3), 'open')
        self.assertEqual(swing.classify(5, .5, 6), 'neutral')

    def test_a_right_angle_has_no_direction(self):
        self.assertEqual(swing.classify(89, 2, 3), 'too_close_to_call')


class Measure(unittest.TestCase):
    def check(self, position, reference_angle, face_angle, expected):
        result = swing.measure(position, line(face_angle), line(reference_angle), 'right', 3, .1)
        self.assertEqual(result['status'], expected)
        mirrored = swing.measure(position, mirror(line(face_angle)), mirror(line(reference_angle)), 'left', 3, .1)
        self.assertEqual(mirrored['status'], expected)
        self.assertAlmostEqual(mirrored['deviation_deg'], result['deviation_deg'], places=1)

    def test_more_upright_than_the_spine_is_open_at_p2_and_p6(self):
        for position in ('P2', 'P6'):
            self.check(position, 30, 20, 'open')
            self.check(position, 30, 40, 'closed')
            self.check(position, 30, 31, 'neutral')

    def test_more_upright_than_the_forearm_is_open_at_the_top(self):
        self.check('P4', -40, -30, 'open')
        self.check('P4', -40, -50, 'closed')
        self.check('P4', -40, -39, 'neutral')

    def test_rotation_through_vertical_and_horizontal_wraps(self):
        self.assertAlmostEqual(swing.measure('P2', line(-10), line(30), 'right', 3, .1)['deviation_deg'], 40, places=1)
        self.assertAlmostEqual(swing.measure('P4', line(80), line(-80), 'right', 3, .1)['deviation_deg'], -20, places=1)

    def test_a_spine_leaning_away_from_the_ball_stops_the_run(self):
        with self.assertRaisesRegex(SystemExit, 'handedness'):
            swing.measure('P2', line(20), line(30), 'left', 3, .1)

    def test_an_unexpected_forearm_lean_gives_no_direction(self):
        result = swing.measure('P4', line(20), line(40), 'right', 3, .1)
        self.assertEqual(result['status'], 'too_close_to_call')
        self.assertIn('undetermined', result['warning'])
        self.assertIn('undetermined', swing.caption_for(result, 3)[2])

    def test_short_lines_cannot_reach_neutral(self):
        short = swing.measure('P2', line(30, 25), line(30, 100), 'right', 3, 1)
        self.assertEqual(short['deviation_deg'], 0)
        self.assertEqual(short['status'], 'too_close_to_call')


class ReadAnnotations(unittest.TestCase):
    def rejected(self, data, message):
        with self.assertRaisesRegex(SystemExit, message):
            swing.read_annotations(data, 3, 1, BOUNDS)

    def test_valid_marks_cover_only_the_expected_positions(self):
        results = swing.read_annotations(marks(), 3, .1, BOUNDS)
        self.assertEqual(set(results), {'P1', 'P2', 'P3', 'P4', 'P5', 'P6', 'P7'})
        for position in ('P1', 'P3', 'P5', 'P7'):
            self.assertEqual(results[position]['status'], 'not_measurable')
        self.assertEqual(results['P2']['status'], 'open')
        self.assertEqual(results['P6']['status'], 'unreadable')

    def test_unmeasured_positions_cannot_be_marked(self):
        for position in ('P1', 'P3', 'P5', 'P7', 'P8', 'P9', 'P10'):
            data = marks()
            data['positions'][position] = data['positions']['P2']
            self.rejected(data, 'positions must contain exactly')

    def test_every_measurable_position_must_be_addressed(self):
        data = marks()
        del data['positions']['P4']
        self.rejected(data, 'positions must contain exactly')

    def test_invalid_settings_are_rejected(self):
        for key, value, message in (('handedness', 'both', 'handedness'), ('view', 'face_on', 'down_the_line')):
            data = marks()
            data[key] = value
            self.rejected(data, message)

    def test_invalid_points_are_rejected(self):
        for point, message in (([999, 10], 'outside'), ([10], r'\[x, y\]'), (['a', 10], r'\[x, y\]'), ([math.nan, 10], r'\[x, y\]')):
            data = marks()
            data['positions']['P2']['clubface']['toe'] = point
            self.rejected(data, message)
        data = marks()
        data['positions']['P2']['clubface']['toe'] = data['positions']['P2']['clubface']['heel']
        self.rejected(data, 'two different')

    def test_unreadable_needs_a_reason(self):
        data = marks()
        data['positions']['P6'] = {'status': 'unreadable', 'reason': ' '}
        self.rejected(data, 'reason')


class Commands(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        work = self.work = self.root / 'work'
        (work / 'frames').mkdir(parents=True)
        rows = []
        for i in range(1, 11):
            name = f'frames/frame_{i:06d}.png'
            frame = Image.new('RGB', SIZE, '#507050')
            frame.putpixel((40, 60), (255, 0, 0))
            frame.save(work / name)
            rows.append({'index': i, 'file': name, 'timestamp_seconds': i / 30})
        (work / 'manifest.json').write_text(json.dumps({'source': 'test', 'decoded_size': list(SIZE), 'frame_count': 10, 'frames': rows}))
        self.selections = work / 'selections.json'
        self.selections.write_text(json.dumps({f'P{i}': i for i in range(1, 11)}))
        self.annotations = self.root / 'annotations.json'
        self.annotations.write_text(json.dumps(marks()))

    def export(self, crop=None, scale=2, square=False, clubface=True, tolerance=3, point_error=.1):
        out = self.root / 'exports'
        swing.export(self.work, self.selections, out, crop, scale, 200, square,
                     self.annotations if clubface else None, tolerance, point_error)
        return out

    def cli(self, *extra):
        out = self.root / 'exports'
        argv = ['swing.py', 'export', str(self.work), str(self.selections), str(out), '--scale', '2', '--grid-tile-width', '200', *extra]
        with mock.patch.object(sys, 'argv', argv):
            swing.main()
        return out

    def test_a_standard_run_writes_only_the_clean_set(self):
        out = self.cli()
        expected = {f'P{i:02d}.jpg' for i in range(1, 11)} | {'P1-P10.jpg', 'selection_manifest.json'}
        self.assertEqual({p.name for p in out.iterdir()}, expected)
        self.assertNotIn('clubface', (out / 'selection_manifest.json').read_text())

    def test_clubface_flag_adds_a_folder_and_keeps_the_clean_set_identical(self):
        (self.root / 'plain').mkdir()
        swing.export(self.work, self.selections, self.root / 'plain' / 'run', None, 2, 200, False)
        plain = {p.name: p.read_bytes() for p in (self.root / 'plain' / 'run').iterdir()}
        out = self.cli('--clubface', str(self.annotations), '--point-error', '.1')
        clean = {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()}
        self.assertEqual(plain, clean)
        folder = out / 'clubface'
        self.assertEqual({p.name for p in folder.iterdir()},
                         {f'P{i:02d}.jpg' for i in range(1, 11)} | {'P1-P10.jpg', 'clubface_manifest.json'})
        for name in [f'P{i:02d}.jpg' for i in range(1, 11)] + ['P1-P10.jpg']:
            with Image.open(folder / name) as a, Image.open(out / name) as b:
                self.assertEqual(a.size, b.size, name)
        saved = json.loads((folder / 'clubface_manifest.json').read_text())
        self.assertEqual(saved['neutral_tolerance_deg'], 3)
        self.assertEqual(saved['point_error_px'], .1)
        self.assertEqual(saved['positions']['P2']['status'], 'open')

    def test_neutral_tolerance_reaches_the_verdict(self):
        out = self.cli('--clubface', str(self.annotations), '--point-error', '.1', '--neutral-tolerance', '15')
        saved = json.loads((out / 'clubface' / 'clubface_manifest.json').read_text())
        self.assertEqual(saved['positions']['P2']['status'], 'neutral')

    def test_clubface_settings_need_the_flag(self):
        for extra in (('--neutral-tolerance', '5'), ('--point-error', '2'), ('--neutral-tolerance', '0')):
            with mock.patch('sys.stderr'), self.assertRaises(SystemExit):
                self.cli(*extra)
            self.assertFalse((self.root / 'exports').exists())

    def test_bad_marks_leave_no_output(self):
        data = marks()
        data['view'] = 'face_on'
        self.annotations.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, 'down_the_line'):
            self.export()
        self.assertFalse((self.root / 'exports').exists())
        self.annotations.write_text('not json')
        with self.assertRaisesRegex(SystemExit, 'Could not read'):
            self.export()
        self.annotations.unlink()
        with self.assertRaisesRegex(SystemExit, 'Could not read'):
            self.export()
        self.assertFalse((self.root / 'exports').exists())

    def test_invalid_clubface_settings_are_rejected(self):
        with self.assertRaisesRegex(SystemExit, 'Neutral tolerance'):
            self.export(tolerance=-1)
        with self.assertRaisesRegex(SystemExit, 'point error'):
            self.export(point_error=0)

    def test_points_outside_the_crop_are_rejected(self):
        with self.assertRaisesRegex(SystemExit, 'outside'):
            self.export(crop=[0, 0, 60, 60])

    def test_lines_land_where_crop_and_scale_put_them(self):
        crop = [20, 40, 280, 380]
        out = self.export(crop=crop, scale=3)
        heel, toe = marks()['positions']['P2']['clubface']['heel'], marks()['positions']['P2']['clubface']['toe']
        mid = ((heel[0] + toe[0]) / 2, (heel[1] + toe[1]) / 2)
        with Image.open(out / 'clubface' / 'P02.jpg') as image:
            r, g, b = image.convert('RGB').getpixel((round((mid[0] - crop[0]) * 3), round((mid[1] - crop[1]) * 3)))
        expected = Image.new('RGB', (1, 1), swing.STATUS_COLOURS['open']).getpixel((0, 0))
        self.assertLess(max(abs(r - expected[0]), abs(g - expected[1]), abs(b - expected[2])), 40)

    def test_only_labelled_positions_change(self):
        out = self.export()
        def changed(name):
            with Image.open(out / 'clubface' / name) as a, Image.open(out / name) as b:
                return ImageChops.difference(a.convert('L'), b.convert('L')).getextrema()[1] > 24
        for i in range(1, 8):
            self.assertTrue(changed(f'P{i:02d}.jpg'), i)
        for i in (8, 9, 10):
            self.assertFalse(changed(f'P{i:02d}.jpg'), i)

    def test_square_collage_keeps_its_size(self):
        out = self.export(square=True)
        with Image.open(out / 'clubface' / 'P1-P10.jpg') as image:
            self.assertEqual(image.size, (406, 1024))

    def test_zoom_grid_labels_match_source_pixels(self):
        out = self.root / 'zoom.png'
        swing.zoom(self.work, 1, out, [30, 50, 50, 70], 400)
        with Image.open(out) as image:
            # 20 source px at 20x, under the 70 px label margin: source (40, 60) spans 270-290 and 270-290.
            self.assertEqual(image.size, (470, 470))
            red, green, blue = image.convert('RGB').getpixel((280, 285))
        self.assertGreater(red, 200)
        self.assertLess(green, 40)
        self.assertLess(blue, 40)

    def test_zoom_rejects_bad_input_and_will_not_overwrite(self):
        out = self.root / 'zoom.png'
        with self.assertRaisesRegex(SystemExit, 'Frame'):
            swing.zoom(self.work, 11, out, None, 400)
        with self.assertRaisesRegex(SystemExit, 'Box'):
            swing.zoom(self.work, 1, out, [0, 0, 999, 10], 400)
        swing.zoom(self.work, 1, out, None, 400)
        with self.assertRaisesRegex(SystemExit, 'already exists'):
            swing.zoom(self.work, 1, out, None, 400)


if __name__ == '__main__':
    unittest.main()
