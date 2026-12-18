from pathlib import Path

import numpy as np

brainreg_dir = Path.cwd() / "tests" / "data" / "brainreg_output"

ATLAS_NAME = "example_mouse_100um"


def test_load_sample_space(segmentation_widget):
    segmentation_widget.atlas_space = False
    segmentation_widget.plugin = "brainglobe-napari-io.brainreg_read_dir"
    segmentation_widget.directory = brainreg_dir
    segmentation_widget.load_brainreg_directory()
    check_loaded_layers(segmentation_widget, 7)
    check_not_editable(segmentation_widget, atlas_space=False)


def test_load_atlas_space(segmentation_widget):
    segmentation_widget.atlas_space = True
    segmentation_widget.plugin = (
        "brainglobe-napari-io.brainreg_read_dir_atlas_space"
    )
    segmentation_widget.directory = brainreg_dir
    segmentation_widget.load_brainreg_directory()
    check_loaded_layers(segmentation_widget, 4)
    check_not_editable(segmentation_widget, atlas_space=True)


def test_layer_deletion(segmentation_widget):
    """
    Check that remove_layers() doesn't remove any layers that were present
    before brainglobe-segmentation added layers
    """
    assert len(segmentation_widget.viewer.layers) == 0
    segmentation_widget.viewer.add_points(np.array([[1, 1], [2, 2]]))
    assert len(segmentation_widget.viewer.layers) == 1
    segmentation_widget.atlas_space = False
    segmentation_widget.plugin = "brainglobe-napari-io.brainreg_read_dir"
    segmentation_widget.directory = brainreg_dir
    segmentation_widget.load_brainreg_directory()
    # Brainreg should load 7 new layers
    check_loaded_layers(segmentation_widget, 8)


def check_loaded_layers(widget, num_layers):
    assert len(widget.viewer.layers) == num_layers
    assert widget.base_layer.name == "Registered image"
    assert widget.atlas.atlas_name == "allen_mouse_50um"
    assert widget.metadata["orientation"] == "psl"
    assert widget.annotations_layer.name == widget.atlas.atlas_name


def check_not_editable(widget, atlas_space=False):
    assert widget.base_layer.editable is False
    assert widget.annotations_layer.editable is False
    if not atlas_space:
        assert widget.viewer.layers["Hemispheres"].editable is False


def test_general(segmentation_widget):
    segmentation_widget.atlas_space = True
    segmentation_widget.plugin = (
        "brainglobe-napari-io.brainreg_read_dir_atlas_space"
    )
    segmentation_widget.directory = brainreg_dir
    segmentation_widget.load_brainreg_directory()
    assert segmentation_widget.mean_voxel_size == 50
    check_defaults(segmentation_widget)
    check_paths(segmentation_widget)


def check_defaults(widget):
    assert widget.track_seg.point_size == int(100 / widget.mean_voxel_size)
    assert widget.track_seg.spline_size == int(50 / widget.mean_voxel_size)
    assert widget.track_seg.track_file_extension == ".points"
    assert widget.region_seg.image_file_extension == ".tiff"
    assert widget.region_seg.brush_size == int(250 / widget.mean_voxel_size)
    assert widget.track_seg.spline_points_default == 1000
    assert widget.track_seg.spline_smoothing_default == 0.1
    assert widget.track_seg.fit_degree_default == 3
    assert widget.track_seg.summarise_track_default is True
    assert widget.region_seg.calculate_volumes_default is True
    assert widget.region_seg.summarise_volumes_default is True
    assert widget.boundaries_string == "Boundaries"


def check_paths(widget):
    assert widget.paths.main_directory == brainreg_dir / "segmentation"

    assert (
        widget.paths.segmentation_directory
        == brainreg_dir / "segmentation" / "atlas_space"
    )

    assert (
        widget.paths.regions_directory
        == brainreg_dir / "segmentation" / "atlas_space" / "regions"
    )

    assert (
        widget.paths.region_summary_csv
        == brainreg_dir
        / "segmentation"
        / "atlas_space"
        / "regions"
        / "summary.csv"
    )
    assert (
        widget.paths.tracks_directory
        == brainreg_dir / "segmentation" / "atlas_space" / "tracks"
    )


def test_remove_layers_after_deleting_track_and_region_layers(
    segmentation_widget_with_data_atlas_space, monkeypatch
):
    """Ensure deleting track or region layers does not break remove_layers."""
    widget = segmentation_widget_with_data_atlas_space
    assert len(widget.track_layers) == 1
    assert len(widget.label_layers) == 1

    track_layer = widget.track_layers[0]
    region_layer = widget.label_layers[0]

    del widget.viewer.layers[track_layer.name]
    assert widget.track_layers == []

    del widget.viewer.layers[region_layer.name]
    assert widget.label_layers == []

    monkeypatch.setattr(
        "brainglobe_segmentation.segment.display_warning",
        lambda *args, **kwargs: True,
    )
    assert widget.remove_layers() is True
    assert len(widget.viewer.layers) == 0
