import unittest

from risk import (
    classify_wind,
    classify_rain,
    classify_snow
)


class TestWeatherRisk(unittest.TestCase):

    def test_wind_thresholds(self):
        self.assertEqual(classify_wind(24, 20000), "LOW")
        self.assertEqual(classify_wind(25, 20000), "MODERATE")
        self.assertEqual(classify_wind(35, 20000), "HIGH")
        self.assertEqual(classify_wind(45, 20000), "SEVERE")
        self.assertEqual(classify_wind(55, 20000), "NO TRAVEL")

    def test_wind_load_rules(self):
        self.assertEqual(classify_wind(45, 35000), "NO TRAVEL")
        self.assertEqual(classify_wind(35, 45000), "SEVERE")

    def test_rain_thresholds(self):
        self.assertEqual(classify_rain(0.09), "LOW")
        self.assertEqual(classify_rain(0.10), "MODERATE")
        self.assertEqual(classify_rain(0.25), "HIGH")
        self.assertEqual(classify_rain(0.50), "SEVERE")
        self.assertEqual(classify_rain(1.00), "SEVERE")
        self.assertEqual(classify_rain(1.01), "NO TRAVEL")

    def test_snow_thresholds(self):
        self.assertEqual(classify_snow(0.49), "LOW")
        self.assertEqual(classify_snow(0.50), "MODERATE")
        self.assertEqual(classify_snow(1.00), "HIGH")
        self.assertEqual(classify_snow(2.00), "SEVERE")
        self.assertEqual(classify_snow(3.00), "SEVERE")
        self.assertEqual(classify_snow(3.01), "NO TRAVEL")


if __name__ == "__main__":
    unittest.main()