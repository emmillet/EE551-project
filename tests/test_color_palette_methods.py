"""
Tests for ColorPalette storage, special methods, and formatted color representation
"""
import pytest
from color_palette import ColorPalette

@pytest.fixture
def palette():
  """Creates a sample palette for testing."""
  return ColorPalette({
      (255, 0, 0): 70.0,
      (0, 0, 255): 30.0
  })

def test_get_colors(palette):
  """Tests that the correct RGB colors are returned."""
  assert palette.get_colors() == [
      (255, 0, 0),
      (0, 0, 255)
  ]

def test_get_proportions(palette):
  """Tests that the correct percentages are returned."""
  assert palette.get_proportions() == [70.0, 30.0]

def test_str(palette):
  """ Tests the string representation of the palette."""
  expected = (
      "Color Palette:\n"
      "RGB: (255, 0, 0), Percentage: 70.00%\n"
      "RGB: (0, 0, 255), Percetage: 30.00%\n"
  )
  assert str(palette) == expected


def test_getitem(palette):
  """Tests accessing colors and percentages by index."""
  assert palette[0] == ((255, 0, 0), 70.0)
  assert palette[1] == ((0, 0, 255), 30.0)
  assert palette[-1] == ((0, 0, 255), 30.0)

def test_invalid_index(palette):
  """Tests that an invalid index raises an IndexError."""
  with pytest.raises(IndexError):
    palette[2]

def test_len(palette):
  """Tests that the correct number of colors is returned."""
  assert len(palette) == 2

def test_format_colors(palette):
  """Tests formatted RGB, HEX, and percentage values."""
  expected = [
      {
            "RGB": (255, 0, 0),
            "HEX": "#FF0000",
            "Percentage": 70.0
        },
        {
            "RGB": (0, 0, 255),
            "HEX": "#0000FF",
            "Percentage": 30.0
        }
    ]
    assert palette.format_colors() == expected

def test_empty_palette():
  """ Tests ColorPalette methods when no colors are stored."""
  palette = ColorPalette({})
  assert len(palette) == 0
  assert palette.get_colors() == []
  assert palette.get_proportions() == []
  assert palette.format_colors() == []
  assert str(palette) == "Color Palette:\n"

