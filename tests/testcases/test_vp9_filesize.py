from .base_test_case import BaseTestCase


class TestVP9Filesize(BaseTestCase):
    """VP9 encodes must fit in target_filesize (KiB), at any playback speed."""

    LIMIT = 128

    def makeSource(self):
        # Noise, so that the encoder has a use for the whole bitrate.
        return self.createVideo(
            filters="noise=alls=20:allf=t", audio="sine=frequency=440:duration=3",
        )

    def encodeVP9(self, name, start, end, **options):
        self.encodeClip(start, end, options={
            "output_format": "webm-vp9", "target_filesize": self.LIMIT, "crf": -1,
            "vp9_speed": 5, "twopass": True, "apply_current_filters": True,
            "output_template": name, **options,
        })
        return self.tempdir / f"{name}.webm"

    def assertFits(self, output):
        size = output.stat().st_size
        self.assertLessEqual(size, self.LIMIT * 1024)
        self.assertGreater(size, self.LIMIT * 1024 * 0.6)

    def frameCount(self, output):
        video = next(s for s in self.probeVideo(output)["streams"] if s["codec_type"] == "video")
        return len(self.decodeVideo(output)) // (video["width"] * video["height"] * 3)

    def test_two_pass_fits(self):
        self.openTestVideoFile(self.makeSource())
        self.assertFits(self.encodeVP9("two_pass", 0, 3))
        self.waitUntil(lambda: "+pass2" in self.getLog(), "second pass command log")

    def test_single_pass_fits(self):
        self.openTestVideoFile(self.makeSource())
        self.assertFits(self.encodeVP9("single_pass", 0, 3, twopass=False))

    def test_speed_follows_current_filters_option(self):
        self.openTestVideoFile(self.makeSource())
        self.setProperty("speed", 0.5)
        for apply_filters, duration in ((True, 4), (False, 2)):
            output = self.encodeVP9(f"speed_{apply_filters}", 0, 2,
                                    apply_current_filters=apply_filters)
            self.assertAlmostEqual(
                float(self.probeVideo(output)["format"]["duration"]), duration, delta=0.2)
            # 10 fps source: no frames are lost or repeated in either case.
            self.assertEqual(self.frameCount(output), 20)
            self.assertFits(output)
