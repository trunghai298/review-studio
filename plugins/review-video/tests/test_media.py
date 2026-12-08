import os
import time
import unittest
from unittest import mock

from tests.helpers import TempWork, make_clip
from rvlib import media, paths


def _touch(p, mtime):
    p.write_bytes(b'x' * 10)
    os.utime(p, (mtime, mtime))
    return p


class TakeTest(unittest.TestCase):
    def test_take_newest_orders_by_mtime(self):
        with TempWork() as t:
            now = time.time()
            job = paths.job_dir('job-a', create=True)
            os.utime(job / '.started', (now - 60, now - 60))
            for i, name in enumerate(['c.mp4', 'a.mp4', 'b.mp4']):
                _touch(t.downloads / name, now - 30 + i)
            moved = media.take_newest('job-a', ['clip1.mp4', 'clip2.mp4', 'clip3.mp4'], t.downloads)
            job = paths.job_dir('job-a')
            self.assertEqual(moved, [job / 'clip1.mp4', job / 'clip2.mp4', job / 'clip3.mp4'])
            self.assertFalse(any(t.downloads.iterdir()))

    def test_take_refuses_partial_or_too_few(self):
        with TempWork() as t:
            _touch(t.downloads / 'done.mp4', time.time() - 5)
            _touch(t.downloads / 'x.mp4.crdownload', time.time())
            with self.assertRaises(SystemExit):
                media.take_newest('job-a', ['clip1.mp4', 'clip2.mp4'], t.downloads)
            self.assertTrue((t.downloads / 'done.mp4').exists())
            self.assertFalse(paths.job_dir('job-a').exists() and any(paths.job_dir('job-a').glob('clip*.mp4')))

    def test_take_match_title_with_spaces(self):
        with TempWork() as t:
            _touch(t.downloads / 'Woman_holding_water_bottle_95ab103d.mp4', time.time())
            out = media.take_match('job-a', 'Woman holding water bottle', 'clip1.mp4', t.downloads)
            self.assertTrue(out.is_file())

    def test_take_newest_ignores_files_from_before_the_job(self):
        with TempWork() as t:
            _touch(t.downloads / 'my-holiday.mp4', time.time() - 86400)
            paths.job_dir('job-a', create=True)
            _touch(t.downloads / 'Clip_one_1.mp4', time.time() + 5)
            _touch(t.downloads / 'Clip_two_2.mp4', time.time() + 6)
            with self.assertRaises(SystemExit):
                media.take_newest('job-a', ['clip1.mp4', 'clip2.mp4', 'clip3.mp4'], t.downloads)
            self.assertTrue((t.downloads / 'my-holiday.mp4').exists())
            self.assertFalse(list(paths.job_dir('job-a').glob('clip*.mp4')))

    def test_take_rejects_other_types(self):
        with TempWork() as t:
            _touch(t.downloads / 'a.exe', time.time())
            with self.assertRaises(SystemExit):
                media.take_match('job-a', 'a', 'a.exe', t.downloads)

    def test_take_match_into_assets(self):
        with TempWork() as t:
            _touch(t.downloads / 'Front view 1K.jpg', time.time())
            out = media.take_match('job-a', 'Front view', 'assets/lock/01-front.jpg', t.downloads)
            self.assertEqual(out, paths.job_dir('job-a') / 'assets' / 'lock' / '01-front.jpg')
            self.assertTrue(out.is_file())


class _Resp:
    def __init__(self, url, ctype='image/jpeg', body=b'\xff\xd8jpeg'):
        self._url, self.headers, self._body = url, {'Content-Type': ctype}, body

    def geturl(self):
        return self._url

    def read(self, n=-1):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


class PhotoTest(unittest.TestCase):
    def test_photo_refuses_non_shop_host(self):
        with TempWork():
            with self.assertRaises(SystemExit):
                media.save_photo('job-a', 'https://evil.example/x.jpg', 'p1.jpg')
            self.assertFalse((paths.job_dir('job-a') / 'assets' / 'p1.jpg').exists())

    def test_photo_refuses_redirect_off_host(self):
        with TempWork(), mock.patch('urllib.request.OpenerDirector.open', return_value=_Resp('https://evil.example/x.jpg')):
            with self.assertRaises(SystemExit):
                media.save_photo('job-a', 'https://cdn.shopify.com/s/x.jpg', 'p1.jpg')
            self.assertFalse((paths.job_dir('job-a') / 'assets' / 'p1.jpg').exists())

    def test_photo_allows_page_host(self):
        url = 'https://www.owalalife.com/cdn/shop/x.jpg'
        public = [(2, 1, 6, '', ('23.227.38.65', 443))]
        with TempWork(), mock.patch('urllib.request.OpenerDirector.open', return_value=_Resp(url)), \
                mock.patch('socket.getaddrinfo', return_value=public):
            out = media.save_photo('job-a', url, 'p1.jpg', page_host='www.owalalife.com')
            self.assertEqual(out.read_bytes(), b'\xff\xd8jpeg')

    def test_photo_refuses_http(self):
        with TempWork():
            with self.assertRaises(SystemExit):
                media.save_photo('job-a', 'http://cdn.shopify.com/x.jpg', 'p1.jpg')


class SafetyTest(unittest.TestCase):
    def test_redirect_to_other_host_is_not_followed(self):
        import urllib.request
        h = media._HostCheckedRedirect(media.HOSTS)
        req = urllib.request.Request('https://cdn.shopify.com/x.jpg')
        with self.assertRaises(SystemExit):
            h.redirect_request(req, None, 302, 'Found', {}, 'http://169.254.169.254/latest')

    def test_page_host_must_be_a_public_name(self):
        for bad in ('localhost', '127.0.0.1', '10.0.0.5', 'intranet', '[::1]'):
            with TempWork(), self.assertRaises(SystemExit, msg=bad):
                media.save_photo('job-a', f'https://{bad}/x.jpg', 'p1.jpg', page_host=bad)

    def test_page_host_resolving_to_private_address_is_refused(self):
        fake = [(2, 1, 6, '', ('10.0.0.5', 443))]
        with TempWork(), mock.patch('socket.getaddrinfo', return_value=fake):
            with self.assertRaises(SystemExit):
                media.save_photo('job-a', 'https://shop.example.com/x.jpg', 'p1.jpg', page_host='shop.example.com')

    def test_subdomain_of_page_host_is_dns_checked(self):
        def fake(host, *a, **k):
            return [(2, 1, 6, '', ('127.0.0.1' if host.startswith('internal.') else '23.227.38.65', 443))]
        with TempWork(), mock.patch('socket.getaddrinfo', side_effect=fake):
            with self.assertRaises(SystemExit):
                media.save_photo('job-a', 'https://internal.shop.example.com/x.jpg', 'p1.jpg',
                                 page_host='shop.example.com')

    def test_ffmpeg_and_ffprobe_read_local_files_only(self):
        seen = []
        with mock.patch.object(media, '_run', side_effect=lambda cmd: seen.append(cmd) or '{"streams": [], "format": {}}'):
            media.probe('x.mp4')
            media._ffmpeg('-i', 'x.mp4', 'y.jpg')
        for cmd in seen:
            self.assertIn('-protocol_whitelist', cmd)
            self.assertEqual(cmd[cmd.index('-protocol_whitelist') + 1], 'file')

    def test_every_ffmpeg_input_is_local_only(self):
        # ffmpeg applies -protocol_whitelist to the next -i only, so each input needs its own
        seen = []
        with mock.patch.object(media, '_run', side_effect=lambda cmd: seen.append(cmd) or ''):
            media._ffmpeg('-i', 'a.mp4', '-i', 'b.mp4', '-i', 'c.mp4', '-filter_complex', 'x', 'out.mp4')
        cmd = seen[0]
        inputs = [i for i, a in enumerate(cmd) if a == '-i']
        self.assertEqual(len(inputs), 3)
        for i in inputs:
            self.assertEqual(cmd[i - 2:i], ['-protocol_whitelist', 'file'])


class VideoTest(unittest.TestCase):
    def test_probe_audio_flag(self):
        with TempWork() as t:
            info = media.probe(make_clip(t.work / 'a.mp4', 1, audio=False))
            self.assertFalse(info['has_audio'])
            self.assertEqual((info['width'], info['height']), (720, 1280))
            self.assertAlmostEqual(info['duration'], 1.0, delta=0.1)

    def test_frames_full_size(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            make_clip(job / 'clip1.mp4', 2)
            [f] = media.frames('job-a', 'clip1.mp4', [1.0])
            self.assertEqual(f, job / 'out' / 'clip1-1.0.jpg')
            info = media.probe(f)
            self.assertEqual((info['width'], info['height']), (720, 1280))

    def test_frames_at_the_very_end(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            make_clip(job / 'clip1.mp4', 2)
            [f] = media.frames('job-a', 'clip1.mp4', [1.99])
            self.assertTrue(f.is_file())
            with self.assertRaises(SystemExit):
                media.frames('job-a', 'clip1.mp4', [5.0])

    def test_crop_size(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            make_clip(job / 'clip1.mp4', 1)
            [f] = media.frames('job-a', 'clip1.mp4', [0.5])
            (job / 'assets' / 'src.jpg').write_bytes(f.read_bytes())
            out = media.crop('job-a', 'src.jpg', 10, 20, 100, 200, 'lock/01-front.jpg')
            self.assertEqual(out, job / 'assets' / 'lock' / '01-front.jpg')
            info = media.probe(out)
            self.assertEqual((info['width'], info['height']), (100, 200))

    def test_sheet_rows(self):
        with TempWork():
            job = paths.job_dir('job-a', create=True)
            make_clip(job / 'clip1.mp4', 2)
            make_clip(job / 'clip2.mp4', 2)
            out = media.contact_sheet('job-a')
            self.assertEqual(out, job / 'out' / 'clips.jpg')
            self.assertEqual(media.probe(out)['height'], 2 * media.SHEET_H)


if __name__ == '__main__':
    unittest.main()
