import tempfile
import unittest
from pathlib import Path

from prepare_flight_profiles import latest_tekapo_assets, write_downloads


def asset(version, suffix=''):
    name = f'tekapo_full_detail_streaming-{version}{suffix}.zip'
    return dict(name=name, state='uploaded', size=2_174_767, browser_download_url='https://example.test/'+name)


def release(version, assets):
    return dict(tag_name=f'bases-tekapo-full-detail-streaming-{version}',
                draft=False, published_at=f'2026-12-{version:02d}T12:00:00Z', assets=assets)


class TekapoReleaseTests(unittest.TestCase):
    def test_update_only_release_reuses_full_downloads(self):
        jpeg = asset(6)
        bc1 = asset(5, '-bc1')
        web = asset(6, '-bc1-web')
        update = asset(7, '-bc1-web-update')
        pages = [[release(5, [asset(5), bc1]), release(6, [jpeg, web]), release(7, [update])]]
        downloads = latest_tekapo_assets(pages)
        self.assertEqual(downloads, (jpeg, bc1, web, update))
        with tempfile.TemporaryDirectory() as path:
            site = Path(path)
            write_downloads(site, *downloads)
            text = (site/'tekapo-downloads.html').read_text(encoding='utf-8')
            self.assertIn(update['browser_download_url'], text)
            self.assertIn(web['browser_download_url'], text)

    def test_newer_full_package_hides_older_update(self):
        web = asset(8, '-bc1-web')
        pages = [[release(7, [asset(7, '-bc1-web-update')]), release(8, [asset(8), web])]]
        self.assertEqual(latest_tekapo_assets(pages)[2:], (web, None))


if __name__ == '__main__':
    unittest.main()
