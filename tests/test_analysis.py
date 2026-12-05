import csv
import json
import math
from pathlib import Path

import numpy as np
from PIL import Image
import pytest
import tifffile

from organoids.benchmark import compare
from organoids.cli import main
from organoids.images import read_field, read_labels
from organoids.segment import check_model, fluorescence_3d


def read_csv(path: Path):
    with path.open(encoding="utf-8-sig", newline="") as source:
        return list(csv.DictReader(source))


def test_imported_2d_masks_preserve_labels_geometry_and_qc(tmp_path):
    image = np.tile(np.arange(32, dtype=np.uint8), (32, 1))
    labels = np.zeros_like(image, dtype=np.uint32)
    labels[:5, :6] = 90001
    labels[2:6, 6:11] = 19
    labels[2:4, 8:10] = 0
    source, mask, output = (tmp_path / name for name in ("明场.png", "实例.tif", "results"))
    Image.fromarray(image).save(source)
    tifffile.imwrite(mask, labels)
    assert main(["analyze", "--input", str(source), "--out", str(output), "--mode", "brightfield-2d",
                 "--mask", str(mask), "--spacing-um", "2,3", "--min-focus", "0.02"]) == 0
    rows = {int(row["label_id"]): row for row in read_csv(output / "objects.csv")}
    assert set(rows) == {19, 90001}
    assert float(rows[19]["area_um2"]) == 16 * 2 * 3
    assert float(rows[19]["equivalent_diameter_um"]) == pytest.approx(math.sqrt(4 * 96 / math.pi))
    assert 0 < float(rows[19]["circularity"]) <= 1
    assert set(rows[90001]["qc_flags"].split("|")) == {"touches_border", "possible_contact", "low_focus"}
    saved_mask = output / "field-0001" / "labels.ome.tif"
    assert np.array_equal(read_labels(saved_mask), labels)
    assert (output / "field-0001" / "overlay.png").exists()


def test_batch_reports_failures_and_keeps_uncalibrated_success(tmp_path):
    source, masks = tmp_path / "images", tmp_path / "masks"
    source.mkdir()
    masks.mkdir()
    for name in ("known", "missing"):
        Image.fromarray(np.arange(400, dtype=np.uint8).reshape(20, 20)).save(source / f"{name}.png")
    label = np.zeros((20, 20), np.uint8)
    label[2:5, 3:7] = 255
    label[13:18, 14:18] = 255
    Image.fromarray(label).save(masks / "known.png")
    manifest = tmp_path / "samples.csv"
    manifest.write_text("image,sample_id,donor_id,batch_id,organ_hint\nknown.png,S1,D1,B1,intestine\nmissing.png,S2,D2,B2,liver\n",
                        encoding="utf-8")
    output = tmp_path / "results"
    assert main(["analyze", "--input", str(source), "--out", str(output), "--mode", "brightfield-2d",
                 "--samples", str(manifest), "--mask-dir", str(masks), "--mask-kind", "binary"]) == 1
    success, failure = read_csv(output / "fields.csv")
    assert success["object_count"] == "2" and success["donor_id"] == "D1"
    assert success["qc_flags"] == "uncalibrated_xy"
    assert read_csv(output / "objects.csv")[0]["area_um2"] == ""
    assert failure["status"] == "error" and "found 0" in failure["error"]


def test_3d_ome_selection_native_volume_and_import_round_trip(tmp_path):
    data = np.zeros((2, 2, 12, 24, 26), np.uint16)
    block = data[1, 1, 2:9, 5:18, 6:20]
    block[:] = 5000
    block[2:5, 4:9, 4:9] = 0
    source = tmp_path / "stack.ome.tif"
    tifffile.imwrite(source, data, ome=True, photometric="minisblack", metadata={
        "axes": "TCZYX", "PhysicalSizeX": 0.75, "PhysicalSizeY": 1.25, "PhysicalSizeZ": 2.5,
    })
    with pytest.raises(ValueError, match="--time"):
        read_field(source, 3)
    with pytest.raises(ValueError, match="--channel"):
        read_field(source, 3, time=1)
    with pytest.raises(ValueError, match="conflicts"):
        read_field(source, 3, time=1, channel=1, spacing_xyz=(0.75, 1.25, 1))
    output = tmp_path / "volume"
    mode = ["--input", str(source), "--mode", "fluorescence-3d", "--time", "1", "--channel", "1"]
    assert main(["analyze", *mode, "--out", str(output), "--sigma-um", "0", "--threshold", "0.5"]) == 0
    rows = read_csv(output / "objects.csv")
    assert len(rows) == 1
    count = np.count_nonzero(block)
    assert int(rows[0]["voxel_count"]) == count
    assert float(rows[0]["mask_volume_um3"]) == pytest.approx(count * 0.75 * 1.25 * 2.5)
    assert not rows[0]["area_um2"]
    record = json.loads((output / "run.json").read_text(encoding="utf-8"))["fields"][0]
    assert record["image_shape"] == [12, 24, 26]
    assert record["spacing_source"] == "OME-TIFF"
    assert record["channel"] == 1 and record["time"] == 1
    assert set(record["outputs"]["overlays"]) == {"YX", "ZX", "ZY"}
    assert record["outputs"]["overlays"]["ZX"]["preview_size_xy_px"] == [26, 40]
    saved_mask = output / "field-0001" / "labels.ome.tif"
    assert np.array_equal(read_labels(saved_mask) > 0, data[1, 1] > 0)
    imported = tmp_path / "imported"
    assert main(["analyze", *mode, "--out", str(imported), "--mask", str(saved_mask)]) == 0
    assert read_csv(imported / "objects.csv") == rows


def test_plain_tiff_requires_z_axis_and_calibration(tmp_path):
    source = tmp_path / "stack.tif"
    tifffile.imwrite(source, np.zeros((8, 20, 20), np.uint16), photometric="minisblack", metadata=None)
    with pytest.raises(ValueError, match="spacings"):
        read_field(source, 3, axes="ZYX")
    with pytest.raises(ValueError, match="expected ZYX"):
        read_field(source, 3, spacing_xyz=(1, 1, 2))
    field = read_field(source, 3, axes="ZYX", spacing_xyz=(1, 1, 2))
    assert field.spacing == (2, 1, 1)
    blank = fluorescence_3d(field.data, field.spacing, threshold=None, minimum_size=None, sigma_um=1,
                            seed_prominence_um=None)
    assert not blank.labels.any() and blank.field_flags == ["no_contrast"]


def test_anisotropic_3d_watershed_preserves_support_and_flags_split():
    z, y, x = np.ogrid[:23, :65, :90]
    image = ((((z - 11) * 2) ** 2 + (y - 32) ** 2 + (x - 32) ** 2 < 14**2)
             | (((z - 11) * 2) ** 2 + (y - 32) ** 2 + (x - 56) ** 2 < 14**2))
    whole = fluorescence_3d(image, (2, 1, 1), threshold=0.5, minimum_size=None, sigma_um=0,
                            seed_prominence_um=None)
    split = fluorescence_3d(image, (2, 1, 1), threshold=0.5, minimum_size=None, sigma_um=0,
                            seed_prominence_um=2)
    assert whole.labels.max() == 1 and whole.contact_ids == {1}
    assert split.labels.max() == 2 and split.contact_ids == {1, 2}
    assert np.array_equal(split.labels > 0, image)


def test_benchmark_matches_instances_once_and_keeps_count_error():
    truth = np.array([[1, 1, 2, 2], [1, 1, 2, 2]])
    predicted = np.full_like(truth, 10)
    result = compare(predicted, truth, 0.5)
    assert result["true_positives"] == 1 and result["false_negatives"] == 1
    assert result["false_positives"] == 0 and result["signed_count_error"] == -1
    assert result["matched_iou"] == [0.5]
    assert compare(predicted, truth, 0.51)["matched_iou"] == []


def test_model_checksum_rejects_corrupt_weights(tmp_path):
    invalid = tmp_path / "OptimizedModel.tflite"
    invalid.write_bytes(b"wrong")
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        check_model(invalid)

