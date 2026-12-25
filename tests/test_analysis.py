import unittest

import pandas as pd

from analysis import DEGREE_GROUPS, load_data, summarize_fields


class AnalysisTests(unittest.TestCase):
    def test_load_data_has_valid_years_and_all_grouped_fields(self):
        data = load_data()
        grouped_fields = {
            field for fields in DEGREE_GROUPS.values() for field in fields
        }

        self.assertEqual(int(data["Year"].min()), 1970)
        self.assertEqual(int(data["Year"].max()), 2011)
        self.assertEqual(set(data.columns) - {"Year"}, grouped_fields)
        self.assertFalse(data["Year"].duplicated().any())

    def test_summary_uses_selected_years_and_percentage_point_change(self):
        data = pd.DataFrame(
            {
                "Year": [2000, 2001, 2002],
                "Example": [40.0, 47.0, 52.0],
                "Other": [70.0, 69.0, 60.0],
            }
        )

        summary = summarize_fields(data, 2001, 2002).set_index("Degree")

        self.assertEqual(summary.loc["Example", "Start (%)"], 47.0)
        self.assertEqual(summary.loc["Example", "End (%)"], 52.0)
        self.assertEqual(summary.loc["Example", "Change (pp)"], 5.0)
        self.assertEqual(summary.loc["Example", "Parity status"], "Near parity")
        self.assertEqual(summary.loc["Example", "First near-parity year"], 2001)
        self.assertEqual(summary.loc["Other", "Change (pp)"], -9.0)
        self.assertEqual(summary.loc["Other", "Parity status"], "More women")


if __name__ == "__main__":
    unittest.main()
