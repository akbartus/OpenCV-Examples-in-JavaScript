# Data for the RGB-D processing example

A short subset of the **TUM RGB-D benchmark**, sequence `rgbd_dataset_freiburg3_long_office_household`
(Kinect, Freiburg 3 camera), https://cvg.cit.tum.de/data/datasets/rgbd-dataset.

Licence (stated on that page): "Unless stated otherwise, all data in the TUM RGB-D benchmark is licensed under a
Creative Commons 4.0 Attribution License" (CC BY 4.0, https://creativecommons.org/licenses/by/4.0/).
The page asks users to cite: J. Sturm, N. Engelhard, F. Endres, W. Burgard and D. Cremers,
"A Benchmark for the Evaluation of RGB-D SLAM Systems", Proc. IROS 2012.

| File | What |
|---|---|
| `rgb/000.jpg` … `rgb/119.jpg` | 120 colour frames, 320×240 JPEG q85 (about 2.1 MB total) |
| `depth/000.png` … `depth/119.png` | matching depth maps, 320×240 16-bit greyscale PNG, value / 5000 = metres, 0 = no data, registered to the colour image (about 4.1 MB total) |
| `frames.json` | intrinsics, depth scale, per-frame file names, RGB/depth/ground-truth timestamps and ground-truth camera pose |

Made with `tools/asset_generators/tum_rgbd_subset.py <extracted sequence> rgbd_processing --start 1.0 --pairs 120 --step 2 --half`.

Changes from the original:
* Frames from 1.0 s after the first RGB frame (RGB timestamp 1341847981.72…, about 8.3 s); RGB and depth associated
  like TUM's `associate.py` (nearest timestamps within 0.02 s; actual max difference 1 ms), then every 2nd pair kept
  (about 15 fps; a few gaps up to 0.14 s where the sequence has no depth frame).
* Resized 640×480 → 320×240: RGB with area (box) filter, then JPEG; depth by taking the top-left sample of each 2×2
  block (keeps the 16-bit values, does not blend depths across edges).
* Intrinsics halved: fx 267.7, fy 269.6, cx 160.05, cy 123.8 (original fr3: 535.4, 539.2, 320.1, 247.6; the fr3
  images are already undistorted, distortion 0).
* Poses: nearest line of the sequence's `groundtruth.txt` (100 Hz) to each RGB timestamp, unchanged: tx ty tz
  (metres) and qx qy qz qw, position and orientation of the colour camera in the motion-capture frame (camera-to-world).
  The camera moves about 2.3 m around the desk in this subset.
