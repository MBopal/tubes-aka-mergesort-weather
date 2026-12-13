"""AppTest untuk memverifikasi 5 fitur wajib dan edge case aplikasi Streamlit."""

from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

APP_PATH = str(Path(__file__).resolve().parents[1] / "app" / "streamlit_app.py")


class TestStreamlitApp(unittest.TestCase):
    def test_app_default_run_both_algorithms(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30).run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(len(at.info) > 0)

        at.sidebar.text_input[0].input("1, 10, 50, 100").run()
        at.sidebar.button[0].click().run()
        self.assertEqual(len(at.exception), 0)

        cols = list(at.dataframe[0].value.columns)
        self.assertIn("iteratif (ms)", cols)
        self.assertIn("rekursif (ms)", cols)
        self.assertIn("iteratif / rekursif", cols)
        self.assertIn("C(n) iteratif", cols)
        self.assertIn("C(n) rekursif", cols)
        self.assertEqual(len(at.dataframe[0].value), 4)
        self.assertTrue(any("Rasio > 1" in c.value for c in at.caption))
        self.assertTrue(any("5 suhu terendah" in m.value for m in at.markdown))

    def test_app_small_n_and_single_algo(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30).run()
        at.sidebar.multiselect[0].unselect("rekursif")
        at.sidebar.text_input[0].input("2").run()
        at.sidebar.button[0].click().run()
        self.assertEqual(len(at.exception), 0)

        cols = list(at.dataframe[0].value.columns)
        self.assertIn("iteratif (ms)", cols)
        self.assertIn("C(n) iteratif", cols)
        self.assertNotIn("rekursif (ms)", cols)
        self.assertNotIn("iteratif / rekursif", cols)
        self.assertFalse(any("Rasio > 1" in c.value for c in at.caption))
        self.assertTrue(any("2 suhu terendah" in m.value for m in at.markdown))
        self.assertTrue(any("2 suhu tertinggi" in m.value for m in at.markdown))

    def test_app_invalid_inputs_show_error(self):
        at = AppTest.from_file(APP_PATH, default_timeout=30).run()
        at.sidebar.text_input[0].input("10, 4.018").run()
        at.sidebar.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(len(at.error) > 0)

        at.sidebar.text_input[0].input("10, 50").run()
        at.sidebar.multiselect[0].unselect("iteratif").unselect("rekursif")
        at.sidebar.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(len(at.error) > 0)


if __name__ == "__main__":
    unittest.main()
