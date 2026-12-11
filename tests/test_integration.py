
"""Tests for the full image-to-palette workflow."""

import csv

import matplotlib.pyplot as plt
import pytest
from PIL import Image

from color_palette import ColorPalette
from image_analyzer import ImageAnalyzer
from visualization import show_palette


def test_image_to_csv_workflow(tmp_path):
    """Extract a known palette, visualize it, and export the same values."""
    # Make a small image with 70 red pixels and 30 blue pixels
    image_path = tmp_path / "two_colors.png"
    image = Image.new("RGB", (10, 10), (255, 0, 0))
    image.paste((0, 0, 255), (0, 0, 10, 3))
    image.save(image_path)

    # The analyzer should create and keep a ColorPalette object
    analyzer = ImageAnalyzer(image_path)
    palette = analyzer.extract_dominant_colors(2)

    assert isinstance(palette, ColorPalette)
    assert analyzer.palette is palette
    assert list(palette.colors) == [(255, 0, 0), (0, 0, 255)]
    assert palette.colors[(255, 0, 0)] == pytest.approx(70)
    assert palette.colors[(0, 0, 255)] == pytest.approx(30)

    # The visualization should accept the generated palette
    figure = show_palette(analyzer.image, palette, show=False)
    try:
        assert len(figure.axes) == 2
        figure.savefig(tmp_path / "palette_preview.png")
        assert (tmp_path / "palette_preview.png").stat().st_size > 0
    finally:
        plt.close(figure)

    # Check that the CSV matches the generated colors and proportions
    output_path = tmp_path / "exports" / "palette.csv"
    saved_path = palette.export_palette(output_path)
    assert saved_path == output_path

    with saved_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(rows) == 2
    assert rows[0] == {
        "RGB": "(255, 0, 0)",
        "HEX": "#FF0000",
        "Percentage": "70.00"
    }
    assert rows[1] == {
        "RGB": "(0, 0, 255)",
        "HEX": "#0000FF",
        "Percentage": "30.00"
    }


def test_single_color_workflow(tmp_path):
    """A solid image should produce one color even if more are requested."""
    image_path = tmp_path / "solid.png"
    Image.new("RGB", (3, 3), (20, 40, 60)).save(image_path)

    palette = ImageAnalyzer(image_path).extract_dominant_colors(5)
    output_path = palette.export_palette(tmp_path / "solid_palette.csv")

    assert len(palette) == 1
    assert palette[0] == ((20, 40, 60), 100.0)

    with output_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert rows[0]["HEX"] == "#14283C"
    assert rows[0]["Percentage"] == "100.00"

def test_jpg_workflow(tmp_path):
    """Generate and export a palette from a JPG image."""
    image_path = tmp_path / "photo.jpg"
    Image.new("RGB", (20, 20), (30, 80, 120)).save(image_path)

    palette = ImageAnalyzer(image_path).extract_dominant_colors(3)
    output_path = palette.export_palette(tmp_path / "photo_palette.csv")

    with output_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert len(palette) == 1
    assert len(rows) == 1
    assert rows[0]["HEX"] == palette.format_colors()[0]["HEX"]
    assert float(rows[0]["Percentage"]) == pytest.approx(100)


def test_large_image_workflow(tmp_path):
    """Check color proportions when a larger image is resized for extraction."""
    image_path = tmp_path / "wide.png"
    image = Image.new("RGB", (600, 20), (255, 0, 0))
    image.paste((0, 0, 255), (0, 0, 150, 20))
    image.save(image_path)

    analyzer = ImageAnalyzer(image_path)
    palette = analyzer.extract_dominant_colors(2)
    output_path = palette.export_palette(tmp_path / "wide.csv")

    with output_path.open(newline="", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))

    assert analyzer.image.size == (600, 20)
    assert sum(palette.get_proportions()) == pytest.approx(100)
    assert palette.colors[(255, 0, 0)] == pytest.approx(75)
    assert palette.colors[(0, 0, 255)] == pytest.approx(25)
    assert [row["HEX"] for row in rows] == [
        item["HEX"] for item in palette.format_colors()
    ]

def test_missing_image_stops_workflow(tmp_path):
    """Check that a missing image prevents palette generation."""
    image_path = tmp_path / "missing.png"

    with pytest.raises(FileNotFoundError):
        ImageAnalyzer(image_path).extract_dominant_colors(3)

    assert not (tmp_path / "missing_palette.csv").exists()