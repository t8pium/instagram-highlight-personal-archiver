import subprocess
import unittest
from pathlib import Path
from unittest.mock import Mock

from ig_highlight_downloader import download_url, is_likely_instagram_media_url, manifest_url


class Privacy(unittest.TestCase):
    def test_origin_and_manifest(self):
        for base in ("https://scontent.example.cdninstagram.com/a", "https://x.fbcdn.net/b"):
            self.assertEqual(manifest_url(base + "?expires=123#fragment"), base)
        for url in ("http://cdninstagram.com/x", "https://fbcdn.net.example.org",
                    "https://example.org/?scontent", "https://user@fbcdn.net/",
                    "https://[invalid", "https://cdninstagram.com:8888/"):
            self.assertFalse(is_likely_instagram_media_url(url))
            self.assertEqual(manifest_url(url), "")

    def test_redirect_and_error_do_not_write_or_disclose(self):
        ctx = Mock()
        ctx.request.get.return_value.status = 302
        url = "https://media.fbcdn.net/x?temporary=sample"
        path = Mock()
        self.assertFalse(download_url(ctx, url, path)[0])
        ctx.request.get.assert_called_once_with(url, timeout=60000, max_redirects=0)
        ctx.request.get.side_effect = RuntimeError(url)
        self.assertNotIn("temporary", download_url(ctx, url, path)[1])
        path.write_bytes.assert_not_called()

    def test_generated_files_ignored(self):
        for name in ("custom/archive_manifest.json", "custom/a/manifest.json",
                     "custom/video.webm", "ChromeIGDebug/Default/Cookies",
                     "storage_state.json", "cookies.json", "launcher_settings.json"):
            subprocess.run(["git", "check-ignore", "-q", "--", name],
                           cwd=Path(__file__).parent, check=True)
