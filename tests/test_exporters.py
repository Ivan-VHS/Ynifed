from __future__ import annotations

import unittest
import xml.etree.ElementTree as ET

from ynifed.domain import Relation, Snapshot
from ynifed.exporters import render_graph_svg, render_timeline_html


class ExporterTests(unittest.TestCase):
    def setUp(self) -> None:
        self.first = Snapshot(
            snapshot_id="first", content='<script>alert("x")</script>',
            author="tester", project_context="DAK", timestamp_created=1,
            timestamp_modified=1,
        )
        self.second = Snapshot(
            snapshot_id="second", content="Revised decision",
            author="tester", project_context="DAK", timestamp_created=2,
            timestamp_modified=2,
            relations=(Relation("first", "extends", "improved"),),
        )

    def test_html_is_standalone_and_escapes_user_content(self) -> None:
        page = render_timeline_html([self.first, self.second])
        self.assertIn("<!doctype html>", page)
        self.assertIn("&lt;script&gt;", page)
        self.assertNotIn('<script>alert("x")</script>', page)
        self.assertIn("2 snapshots", page)

    def test_svg_is_valid_xml_and_has_graph_edges(self) -> None:
        svg = render_graph_svg([self.first, self.second])
        root = ET.fromstring(svg)
        self.assertTrue(root.tag.endswith("svg"))
        self.assertTrue(any(node.tag.endswith("path") for node in root.iter()))

    def test_empty_timeline_is_rendered(self) -> None:
        self.assertIn("No snapshots yet", render_timeline_html([]))
        self.assertTrue(render_graph_svg([]).startswith("<svg"))


if __name__ == "__main__":
    unittest.main()
