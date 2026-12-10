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


ADDRESS = {'ball': (220, 330), 'butt': (150, 230), 'neck': (120, 140), 'toes': (150, 335)}


def along(t, off, address=ADDRESS):
    """A point t club lengths up the shaft plane from the ball, off club lengths above it (away from the toes)."""
    ball, butt, toes = address['ball'], address['butt'], address['toes']
    length = math.dist(ball, butt)
    ux, uy = (butt[0] - ball[0]) / length, (butt[1] - ball[1]) / length
    normal = (-uy, ux)
    if swing.offset((ball[0] + normal[0], ball[1] + normal[1]), ball, butt, toes) < 0:
        normal = (uy, -ux)
    return (ball[0] + (t * ux + off * normal[0]) * length, ball[1] + (t * uy + off * normal[1]) * length)


def pointing_at(fraction, hosel=(130, 60), address=ADDRESS):
    """Hosel and butt points for a shaft whose extension meets the ground at a fraction from the toes to the ball."""
    toes, ball = address['toes'], address['ball']
    ground = (toes[0] + fraction * (ball[0] - toes[0]), toes[1] + fraction * (ball[1] - toes[1]))
    return {'hosel': hosel, 'butt': (hosel[0] + .6 * (ground[0] - hosel[0]), hosel[1] + .6 * (ground[1] - hosel[1]))}


CLUB_LENGTH = math.dist(ADDRESS['ball'], ADDRESS['butt'])


def plane_marks():
    """Valid plane marks: P2 outside, P3 on plane, P4 between the planes, P5 shallow, P6 unreadable."""
    listed = lambda points: {k: [round(v, 3) for v in p] for k, p in points.items()}
    return {'handedness': 'right', 'view': 'down_the_line', 'address': listed(ADDRESS),
            'camera': {'feature': 'fence post', 'shift_px': 1, 'frames': ['P1', 'P10']}, 'positions': {
        'P2': listed({'clubhead': along(1.2, .2)}), 'P3': listed(pointing_at(.5)),
        'P4': listed({'hands': along(1.4, .12)}), 'P5': listed(pointing_at(1.6)),
        'P6': {'status': 'unreadable', 'reason': 'Clubhead lost in motion blur'}}}


def mirrored(data):
    flip = lambda value: [SIZE[0] - value[0], value[1]] if isinstance(value, list) else value
    data = json.loads(json.dumps(data))
    data['handedness'] = 'left'
    data['address'] = {k: flip(v) for k, v in data['address'].items()}
    data['positions'] = {p: {k: flip(v) for k, v in e.items()} for p, e in data['positions'].items()}
    return data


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


class Plane(unittest.TestCase):
    def check(self, position, points, expected, tolerance=5):
        result = swing.plane_check(position, points, ADDRESS, tolerance, .1)
        self.assertEqual(result['status'], expected, result)
        flipped = {k: (SIZE[0] - x, y) for k, (x, y) in points.items()}
        flipped_address = {k: (SIZE[0] - x, y) for k, (x, y) in ADDRESS.items()}
        self.assertEqual(swing.plane_check(position, flipped, flipped_address, tolerance, .1)['status'], expected)
        return result

    def test_band_needs_the_whole_error_range_on_one_side(self):
        self.assertEqual(swing.band(.5, .1, 0, 1), 'within')
        self.assertEqual(swing.band(-.2, .1, 0, 1), 'below')
        self.assertEqual(swing.band(1.2, .1, 0, 1), 'above')
        self.assertIsNone(swing.band(.95, .1, 0, 1))

    def test_clubhead_against_the_shaft_plane_at_p2_and_p6(self):
        self.assertEqual(self.check('P2', {'clubhead': along(1.2, .2)}, 'outside')['offset_pct'], 20)
        self.check('P2', {'clubhead': along(1.2, -.2)}, 'inside')
        self.check('P2', {'clubhead': along(1.2, .01)}, 'on_plane')
        self.check('P6', {'clubhead': along(1.2, .2)}, 'steep')
        self.check('P6', {'clubhead': along(1.2, -.2)}, 'shallow')
        self.check('P6', {'clubhead': along(1.2, .05)}, 'too_close_to_call')

    def test_tolerance_widens_the_on_plane_band(self):
        self.check('P2', {'clubhead': along(1.2, .2)}, 'on_plane', tolerance=25)

    def test_where_the_shaft_points_at_p3_and_p5(self):
        self.assertAlmostEqual(self.check('P3', pointing_at(.5), 'on_plane')['ground_fraction'], .5, places=2)
        self.check('P3', pointing_at(1.6), 'flat')
        self.check('P3', pointing_at(-.6), 'steep')
        self.check('P5', pointing_at(1.6), 'shallow')
        self.check('P5', pointing_at(-.6), 'steep')
        self.check('P5', pointing_at(1.0), 'too_close_to_call')

    def test_hands_at_the_top_against_both_planes(self):
        self.check('P4', {'hands': along(1.4, .12)}, 'between_planes')
        self.check('P4', {'hands': along(1.4, .6)}, 'above_shoulder_plane')
        self.check('P4', {'hands': along(1.4, -.2)}, 'below_shaft_plane')
        self.check('P4', {'hands': along(1.4, -.05)}, 'too_close_to_call')

    def test_a_reversed_shaft_stops_the_run(self):
        points = pointing_at(.5)
        with self.assertRaisesRegex(SystemExit, 'swapped'):
            swing.plane_check('P3', {'hosel': points['butt'], 'butt': points['hosel']}, ADDRESS, 5, .1)

    def test_a_shaft_parallel_to_the_ground_stops_the_run(self):
        with self.assertRaisesRegex(SystemExit, 'ground line'):
            swing.plane_check('P3', {'hosel': (60, 100), 'butt': (130, 95)}, ADDRESS, 5, .1)


class ReadPlane(unittest.TestCase):
    def rejected(self, data, message):
        with self.assertRaisesRegex(SystemExit, message):
            swing.read_plane(data, 5, 1, BOUNDS)

    def test_valid_marks_and_their_mirror_image_agree(self):
        results = swing.read_plane(plane_marks(), 5, .1, BOUNDS)
        self.assertEqual({p: r['status'] for p, r in results.items()},
                         {'camera': 'still', 'P1': 'reference', 'P2': 'outside', 'P3': 'on_plane', 'P4': 'between_planes', 'P5': 'shallow', 'P6': 'unreadable'})
        flipped = swing.read_plane(mirrored(plane_marks()), 5, .1, BOUNDS)
        self.assertEqual({p: r['status'] for p, r in flipped.items()}, {p: r['status'] for p, r in results.items()})

    def test_wrong_handedness_is_caught(self):
        data = plane_marks()
        data['handedness'] = 'left'
        self.rejected(data, 'handedness')

    def test_address_points_must_make_sense(self):
        for key, value, message in (('butt', [150, 340], 'above the ball'), ('neck', [100, 300], 'neck'),
                                    ('toes', [185, 280], 'toes lie on'), ('neck', [220, 330], 'different')):
            data = plane_marks()
            data['address'][key] = value
            self.rejected(data, message)
        data = plane_marks()
        del data['address']['toes']
        self.rejected(data, 'address must contain exactly')

    def test_positions_must_match_the_checks(self):
        for position in ('P1', 'P7', 'P8'):
            data = plane_marks()
            data['positions'][position] = {'hands': [10, 10]}
            self.rejected(data, 'positions must contain exactly')
        data = plane_marks()
        data['positions']['P2'] = {'hands': [10, 10]}
        self.rejected(data, 'P2: give clubhead')
        data = plane_marks()
        data['positions']['P6'] = {'status': 'unreadable', 'reason': ''}
        self.rejected(data, 'reason')

    def test_camera_shift_decides_between_still_warning_and_abort(self):
        limit = swing.CAMERA_ABORT_PCT * CLUB_LENGTH / 100
        for shift, status in ((0, 'still'), (swing.CAMERA_STILL_PX, 'still'), (swing.CAMERA_STILL_PX + 1, 'suspected_movement'),
                              (limit - .1, 'suspected_movement'), (limit + .1, 'aborted')):
            data = plane_marks()
            data['camera']['shift_px'] = shift
            self.assertEqual(swing.read_plane(data, 5, .1, BOUNDS)['camera']['status'], status, shift)

    def test_an_aborted_check_needs_no_position_marks(self):
        data = plane_marks()
        data['positions'] = {}
        data['camera'] = {'status': 'obvious_movement', 'reason': 'The camera pans to follow the ball'}
        self.assertEqual(swing.read_plane(data, 5, .1, BOUNDS)['camera']['reason'], 'The camera pans to follow the ball')
        data['camera'] = {'feature': 'net frame', 'shift_px': CLUB_LENGTH / 2, 'frames': ['P3', 'P6']}
        result = swing.read_plane(data, 5, .1, BOUNDS)
        self.assertEqual(set(result), {'camera'})
        self.assertIn('net frame shifted', result['camera']['reason'])
        data['camera']['shift_px'] = 1
        self.rejected(data, 'positions must contain exactly')

    def test_no_fixed_feature_is_allowed_with_a_warning(self):
        data = plane_marks()
        data['camera'] = {'status': 'no_fixed_feature'}
        results = swing.read_plane(data, 5, .1, BOUNDS)
        self.assertEqual(results['camera']['status'], 'not_checked')
        self.assertEqual(results['P2']['status'], 'outside')

    def test_camera_entry_is_checked(self):
        good = {'feature': 'post', 'shift_px': 1, 'frames': ['P1', 'P10']}
        for change, message in (({'frames': ['P0', 'P3']}, 'frames'), ({'frames': ['P3', 'P11']}, 'frames'),
                                ({'frames': ['P6', 'P3']}, 'frames'), ({'frames': ['P3', 'P3']}, 'frames'),
                                ({'frames': [3, 6]}, 'frames'), ({'frames': 'P3'}, 'frames'),
                                ({'shift_px': -1}, 'shift_px'), ({'shift_px': True}, 'shift_px'), ({'shift_px': '4'}, 'shift_px'),
                                ({'feature': ' '}, 'feature'), ({'feature': 'x' * 41}, 'feature'), ({'extra': 1}, 'camera must')):
            data = plane_marks()
            data['camera'] = {**good, **change}
            self.rejected(data, message)
        for entry in ({}, 'still', {'status': 'still'}, {'status': 'obvious_movement'}, {'status': 'obvious_movement', 'reason': ''},
                      {'status': 'no_fixed_feature', 'reason': 'x'}):
            data = plane_marks()
            data['camera'] = entry
            self.rejected(data, 'camera')

    def test_settings_are_checked(self):
        data = plane_marks()
        data['view'] = 'face_on'
        self.rejected(data, 'down_the_line')
        data = plane_marks()
        del data['camera']
        self.rejected(data, 'Plane marks must contain exactly')
        data = plane_marks()
        del data['address']
        self.rejected(data, 'Plane marks must contain exactly')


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
        self.plane = self.root / 'plane.json'
        self.plane.write_text(json.dumps(plane_marks()))

    def changed(self, out, folder, name):
        with Image.open(out / folder / name) as a, Image.open(out / name) as b:
            return ImageChops.difference(a.convert('L'), b.convert('L')).getextrema()[1] > 24

    def test_plane_flag_adds_a_folder_and_keeps_the_clean_set_identical(self):
        (self.root / 'plain').mkdir()
        swing.export(self.work, self.selections, self.root / 'plain' / 'run', None, 2, 200, False)
        plain = {p.name: p.read_bytes() for p in (self.root / 'plain' / 'run').iterdir()}
        out = self.cli('--plane', str(self.plane), '--point-error', '.1')
        self.assertEqual(plain, {p.name: p.read_bytes() for p in out.iterdir() if p.is_file()})
        self.assertEqual({p.name for p in (out / 'plane').iterdir()},
                         {f'P{i:02d}.jpg' for i in range(1, 11)} | {'P1-P10.jpg', 'plane_manifest.json'})
        self.assertFalse((out / 'clubface').exists())
        saved = json.loads((out / 'plane' / 'plane_manifest.json').read_text())
        self.assertEqual(saved['plane_tolerance_pct'], 5)
        self.assertEqual(saved['positions']['P2']['status'], 'outside')
        # The address lines are drawn on every frame, including the unlabelled P7-P10.
        for i in range(1, 11):
            self.assertTrue(self.changed(out, 'plane', f'P{i:02d}.jpg'), i)

    def run_with_camera(self, name, camera, *extra):
        data = plane_marks()
        data['camera'] = camera
        self.plane.write_text(json.dumps(data))
        out = self.cli('--plane', str(self.plane), '--point-error', '.1', *extra)
        return out.rename(self.root / name)

    def top_differs(self, first, second, name, height=12):
        with Image.open(first / 'plane' / name) as a, Image.open(second / 'plane' / name) as b:
            strip = (0, 0, a.width, height)
            return ImageChops.difference(a.convert('L').crop(strip), b.convert('L').crop(strip)).getextrema()[1] > 24

    def test_camera_warning_is_on_every_image_and_in_the_manifest(self):
        still = {'feature': 'post', 'shift_px': 1, 'frames': ['P1', 'P10']}
        moved = {'feature': 'post', 'shift_px': 3, 'frames': ['P3', 'P6']}
        for extra in ((), ('--square-grid',)):
            suffix = '-square' if extra else ''
            clean = self.run_with_camera('still' + suffix, still, *extra)
            flagged = self.run_with_camera('moved' + suffix, moved, *extra)
            unchecked = self.run_with_camera('unchecked' + suffix, {'status': 'no_fixed_feature'}, *extra)
            self.assertTrue(self.top_differs(clean, flagged, 'P1-P10.jpg'), extra)
            self.assertTrue(self.top_differs(clean, unchecked, 'P1-P10.jpg'), extra)
        for i in range(1, 11):
            self.assertTrue(self.top_differs(clean, flagged, f'P{i:02d}.jpg'), i)
            self.assertTrue(self.top_differs(clean, unchecked, f'P{i:02d}.jpg'), i)
        read = lambda out: json.loads((out / 'plane' / 'plane_manifest.json').read_text())['camera']
        self.assertEqual(read(clean)['status'], 'still')
        self.assertNotIn('warning', read(clean))
        self.assertEqual(read(flagged)['status'], 'suspected_movement')
        self.assertIn('SUSPECTED CAMERA MOVEMENT', read(flagged)['warning'])
        self.assertIn('P3 to P6', read(flagged)['warning'])
        self.assertIn('NOT CHECKED', read(unchecked)['warning'])
        # The clean images never carry the warning.
        for name in ('P01.jpg', 'P1-P10.jpg'):
            self.assertEqual((clean / name).read_bytes(), (flagged / name).read_bytes())

    def test_abort_keeps_the_photos_and_clubface_and_writes_only_the_reason(self):
        data = plane_marks()
        data['positions'] = {}
        data['camera'] = {'feature': 'net frame', 'shift_px': CLUB_LENGTH / 2, 'frames': ['P3', 'P6']}
        self.plane.write_text(json.dumps(data))
        out = self.cli('--plane', str(self.plane), '--clubface', str(self.annotations), '--point-error', '.1')
        self.assertTrue((out / 'P1-P10.jpg').exists())
        self.assertTrue((out / 'clubface' / 'P1-P10.jpg').exists())
        self.assertEqual([p.name for p in (out / 'plane').iterdir()], ['plane_manifest.json'])
        saved = json.loads((out / 'plane' / 'plane_manifest.json').read_text())
        self.assertEqual(saved['status'], 'aborted')
        self.assertIn('net frame shifted', saved['reason'])
        self.assertNotIn('positions', saved)

    def test_plane_and_clubface_write_separate_folders(self):
        out = self.cli('--plane', str(self.plane), '--clubface', str(self.annotations), '--point-error', '.1')
        self.assertTrue((out / 'plane' / 'plane_manifest.json').exists())
        self.assertTrue((out / 'clubface' / 'clubface_manifest.json').exists())

    def test_plane_tolerance_reaches_the_verdict_and_needs_the_flag(self):
        out = self.cli('--plane', str(self.plane), '--point-error', '.1', '--plane-tolerance', '30')
        saved = json.loads((out / 'plane' / 'plane_manifest.json').read_text())
        self.assertEqual(saved['positions']['P2']['status'], 'on_plane')
        for extra in (('--plane-tolerance', '5'), ('--clubface', str(self.annotations), '--plane-tolerance', '5'),
                      ('--plane', str(self.plane), '--neutral-tolerance', '5')):
            with mock.patch('sys.stderr'), self.assertRaises(SystemExit):
                self.cli(*extra)

    def test_bad_plane_marks_leave_no_output(self):
        data = plane_marks()
        data['handedness'] = 'left'
        self.plane.write_text(json.dumps(data))
        with self.assertRaisesRegex(SystemExit, 'handedness'):
            self.cli('--plane', str(self.plane), '--clubface', str(self.annotations))
        self.plane.write_text('not json')
        with self.assertRaisesRegex(SystemExit, 'Could not read plane'):
            self.cli('--plane', str(self.plane))
        self.assertFalse((self.root / 'exports').exists())

    def test_plane_marks_land_where_crop_and_scale_put_them(self):
        crop = [20, 40, 280, 380]
        out = self.root / 'exports'
        swing.export(self.work, self.selections, out, crop, 3, 200, False, None, 3, .1, self.plane, 5)
        head = plane_marks()['positions']['P2']['clubhead']
        with Image.open(out / 'plane' / 'P02.jpg') as image:
            pixel = image.convert('RGB').getpixel((round((head[0] - crop[0]) * 3), round((head[1] - crop[1]) * 3)))
        expected = Image.new('RGB', (1, 1), swing.PLANE_COLOURS['outside']).getpixel((0, 0))
        self.assertLess(max(abs(a - b) for a, b in zip(pixel, expected)), 40)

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
