# Credits and licences

The example code in this repository is released under the repository's [LICENSE](LICENSE).
This file lists every third-party library, model file, image and video used by the examples, where it came from,
its licence, and what was changed. If you reuse an asset, keep its credit.

## Libraries (loaded at runtime, not bundled unless stated)

| Library | Used by | Licence | Source |
|---|---|---|---|
| OpenCV.js 4.10.0 | all examples | Apache-2.0 | https://docs.opencv.org/4.10.0/opencv.js |
| Custom OpenCV.js build with the contrib modules `rapid`, `rgbd` (LINEMOD, surface normals, plane segmentation, depth cleaning, depth registration, photometric RGB-D odometry; no KinectFusion, no ICP odometry) and `dpm` (Deformable Part-based Models), extra calib3d bindings (calibration, stereo rectification, StereoSGBM) (bundled: `rapid_3d_tracking/opencv_rapid.js`) | RAPID 3D tracking, LINEMOD + RAPID, camera calibration, structure from motion, RGB-D / DPM pages | Apache-2.0 (OpenCV 4.10.0 and opencv_contrib 4.10.0); parts of `rgbd` also BSD (Willow Garage; Anatoly Baksheev), `dpm` also BSD-3 (Itseez) | built with `custom_opencv_build/build.sh` from https://github.com/opencv/opencv and https://github.com/opencv/opencv_contrib |
| three.js 0.170.0 (and its GLTFLoader / OrbitControls add-ons) | ArUco pose, RAPID 3D tracking, structure from motion | MIT | https://threejs.org, loaded from jsDelivr |
| Tesseract.js 5.1.1 and its `eng` language data | number plate recognition | Apache-2.0 | https://github.com/naptha/tesseract.js (loaded from jsDelivr when "Read plate" is pressed) |
| Roboto font (Google Fonts, loaded from fonts.googleapis.com, not bundled) | all pages | SIL Open Font License 1.1 | https://fonts.google.com/specimen/Roboto |

## Algorithms and ideas

| What | Credit |
|---|---|
| RAPID, OLS and GOS trackers | OpenCV contrib `rapid` module (Pavel Rojtberg); C. Harris and C. Stennett, "RAPID: a video rate object tracker", BMVC 1990; H. Wuest et al., "Adaptive line tracking with multiple hypotheses", ISVC 2005; B.-K. Seo et al., "Optimal local searching for fast and robust textureless 3D object tracking in highly cluttered backgrounds", TVCG 2014 |
| Invisibility cloak calibration box and circular hue statistics | idea from [madebyparth/invisibility-cloak](https://github.com/madebyparth/invisibility-cloak) (MIT, licence in `third_party_licenses/`), re-implemented in JavaScript |
| Bubble sheet grading | method after the PyImageSearch OMR tutorial (Adrian Rosebrock) |

## Model files

| File | Licence | Source |
|---|---|---|
| `number_plate_recognition/haarcascade_russian_plate_number.xml` | Apache-2.0 (OpenCV) | https://github.com/opencv/opencv/tree/4.x/data/haarcascades |
| `assets/video/box.ply` (cookie box mesh) | Apache-2.0 (OpenCV) | OpenCV `samples/cpp/tutorial_code/calib3d/real_time_pose_estimation/Data` |
| `assets/models/Fox.glb` (animated fox, used in planar image tracking) | model: PixelMannen, CC0 1.0; rigging and animation: tomkranis, CC BY 4.0; glTF conversion: @AsoboStudio and @scurest, CC BY 4.0 | Khronos glTF Sample Assets, https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox (unchanged) |
| `dpm_detection/inriaperson.xml`, `person.xml`, `car.xml`, `bicycle.xml` (DPM star-cascade models) | MIT (voc-release5; licence text in `third_party_licenses/MIT-rbgirshick-voc-dpm.txt`) | opencv_extra `testdata/cv/dpm/VOC2007_Cascade/` (https://github.com/opencv/opencv_extra), converted by the OpenCV project from the pretrained models of voc-release5 by P. Felzenszwalb, R. Girshick, D. McAllester, D. Ramanan (https://github.com/rbgirshick/voc-dpm); unchanged |


## Images and videos

### From the OpenCV project (Apache-2.0)

Source: https://github.com/opencv/opencv (`samples/data` unless stated). Modifications are listed per file.

| File in this repo | Original | Changes |
|---|---|---|
| `assets/video/box.mp4` | `samples/cpp/tutorial_code/calib3d/real_time_pose_estimation/Data/box.mp4` | re-encoded to H.264, audio removed |
| `assets/video/box_reference.jpg` | same folder, `resized_IMG_3875.JPG` | renamed |
| `image_tracking/box_top.jpg` | derived from `resized_IMG_3875.JPG` | box lid perspective-rectified to 516×378 px (25.8 × 18.9 cm); lid corners from lines fitted to the lid's physical edges |
| `textured_3d_tracking/box_side_long.jpg`, `box_side_short.jpg` | derived from `resized_IMG_3875.JPG` | the box's two visible side faces perspective-rectified to 20 px/cm (corners from line fits to the silhouette edges and vanishing points) |
| `background_removal/vtest.mp4` | `samples/data/vtest.avi` | converted to MP4 |
| `image_tracking/graf1.jpg` | `samples/data/graf1.png` | converted to JPEG, resized |
| `deformable_tracking/butterfly_target.jpg` | `samples/data/butterfly.jpg` | re-saved as JPEG |
| `deformable_tracking/synth_background.jpg` | `samples/data/leuvenA.jpg` | scaled to 640×480 |
| `rapid_3d_tracking/fruits_label.jpg` | `samples/data/fruits.jpg` | resized to 256 px |
| `camera_calibration/samples/left01.jpg` … `left14.jpg` (13 files; there is no `left10.jpg` upstream) | `samples/data/left01.jpg` … `left14.jpg` | none |
| `structure_from_motion/images/synthetic/tex_graf1.jpg`, `tex_building.jpg`, `tex_fruits.jpg`, `tex_starry_night.jpg`, `tex_board.jpg` | `samples/data/graf1.png`, `building.jpg`, `fruits.jpg`, `starry_night.jpg`, `board.jpg` | resized to 640 px wide |

### From opencv_contrib (Apache-2.0)

| File in this repo | Original | Changes |
|---|---|---|
| `structure_from_motion/images/sagrada/resized_IMG_2889.jpg` … `resized_IMG_2892.jpg` (Sagrada Família) | https://github.com/opencv/opencv_contrib/tree/4.x/modules/sfm/samples/data/images | none |

### From opencv_extra test data

opencv_extra has no separate licence file; it is test data published by the OpenCV project alongside the Apache-2.0 library.

| File in this repo | Original | Changes |
|---|---|---|
| `panorama_stitching/images/boat1.jpg` … `boat3.jpg` | https://github.com/opencv/opencv_extra/tree/4.x/testdata/stitching (`boat1.jpg` …) | resized to 1000 px wide |
| `panorama_stitching/images/budapest1.jpg` … `budapest4.jpg` | same folder | none |

### Udacity (MIT, licence text in `third_party_licenses/MIT-udacity-CarND-LaneLines-P1.txt`)

| File in this repo | Original | Changes |
|---|---|---|
| `lane_tracking/solidWhiteRight.mp4` | https://github.com/udacity/CarND-LaneLines-P1 `test_videos/solidWhiteRight.mp4` | none |
| `lane_tracking/solidYellowLeft.mp4` | same, `test_videos/solidYellowLeft.mp4` | re-encoded to 2.0 MB |

### Other open-source projects (MIT; licence texts in `third_party_licenses/`)

| File in this repo | Original | Copyright | Source | Changes |
|---|---|---|---|---|
| `aruco_markers/aruco_5x5_sheet.mp4` (ArUco pose page) | `benchmark/test.mp4` | (c) 2024 Tangent-H | https://github.com/TangentH/AR-Gallery | scaled 1920×1080 → 640×360, audio removed, H.264 |
| `qr_code_reading/qr_sheet.mp4` | `media/test.mp4` | (c) 2021 Temuge Batpurev | https://github.com/TemugeB/QR_code_orientation_OpenCV | re-encoded to H.264 |

### SmartDoc 2015 dataset (CC BY 4.0)

| File in this repo | Original | Changes |
|---|---|---|
| `rectangle_detection_doc_scanner/document_video.mp4`, `document_video_gt.json` | SmartDoc 2015 Challenge 1 v2.0.0, `background01/tax001` and `background03/tax001` (frames and corner annotations), https://github.com/jchazalon/smartdoc15-ch1-dataset | frames joined into a 20 fps video, scaled to 640×360, H.264; corners scaled by 1/3 and reordered TL, TR, BR, BL |

Citation required by the dataset: J.-C. Burie, J. Chazalon, M. Coustaty, S. Eskenazi, M. M. Luqman, M. Mehri, N. Nayef, J.-M. Ogier, S. Prum and M. Rusiñol, "ICDAR2015 Competition on Smartphone Document Capture and OCR (SmartDoc)", ICDAR 2015.
The filmed page is a US tax form (public domain US government document).

### Tyrol Church Photogrammetry Dataset (CC BY 4.0)

| File in this repo | Credit | Source | Changes |
|---|---|---|---|
| `structure_from_motion/images/church/DJI_0352.jpg`, `DJI_0354.jpg` … `DJI_0370.jpg` (10 photos, every second one) | Shahriar Shahrabi, church in Rein in Taufers, South Tyrol, captured 14.7.2020 | https://github.com/IRCSS/Tyrol-Church-Photogrammetry-Dataset (licence CC BY 4.0, https://creativecommons.org/licenses/by/4.0/) | resized from 5472 px to 1000 px wide, JPEG quality 65 |

### TUM RGB-D benchmark (CC BY 4.0)

| File in this repo | Original | Changes |
|---|---|---|
| `rgbd_processing/rgb/000.jpg` … `119.jpg`, `rgbd_processing/depth/000.png` … `119.png`, `rgbd_processing/frames.json` | `rgbd_dataset_freiburg3_long_office_household`, https://cvg.cit.tum.de/data/datasets/rgbd-dataset | 120 RGB/depth pairs (every second associated pair from 1.0 s, about 8.3 s), 640×480 → 320×240 (depth: 2×2 top-left sample, still 16-bit, scale 5000), RGB to JPEG, intrinsics halved, ground-truth poses for these timestamps collected into JSON; made with `tools/asset_generators/tum_rgbd_subset.py` |

Citation requested by the dataset: J. Sturm, N. Engelhard, F. Endres, W. Burgard and D. Cremers, "A Benchmark for the Evaluation of RGB-D SLAM Systems", IROS 2012.

### Wikimedia Commons

| File in this repo | Author | Licence | Source | Changes |
|---|---|---|---|---|
| `number_plate_recognition/images/moskvich_snow.jpg` | Artyom Svetlov | CC BY 4.0 | https://commons.wikimedia.org/wiki/File:Auto_Moskvich-412-028_(Izh)_Bolotnikovskaya_Street_53,_Moscow_Bolotnikovskaya_Street_53,_Moscow_%D0%A0193%D0%A1%D0%A1177_2025-02_1141.JPG | 960 px thumbnail |
| `number_plate_recognition/images/moskvitch_parking.jpg` | Artyom Svetlov | CC BY 4.0 | https://commons.wikimedia.org/wiki/File:Auto_Moskvitch_2140_Moscow_Otkrytoye_Highway_%D0%92583%D0%90%D0%9D777_2014-06_1404053276.JPG | 960 px thumbnail, re-encoded |
| `number_plate_recognition/images/toyota_front.jpg` | Rakoon | CC0 | https://commons.wikimedia.org/wiki/File:4373_Russian_license_plate_Toyota_car.jpg | 960 px thumbnail |
| `deformable_tracking/flag_mexico.mp4` | Diegoromch, "Bandera de México ondeante" (2025) | CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:Bandera_de_M%C3%A9xico_ondeante.webm | cropped 960×720 at (110,170), scaled to 640×480, re-encoded H.264, audio removed. This adapted clip is shared under CC BY-SA 4.0 |
| `deformable_tracking/flag_mexico_frame_ref.jpg` | frame 290 of the flag clip above (Diegoromch) | CC BY-SA 4.0 | same as above | flag perspective-rectified to 500×300. Shared under CC BY-SA 4.0 |
| `shape_detect_matching/shapes_montessori.mp4` | Nelly Coroir, "2.2.4. Vie sensorielle premier tiroir de géométrie" | CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:2.2.4._Vie_sensorielle_premier_tiroir_de_g%C3%A9om%C3%A9trie.webm | trimmed to 0:21–0:41, scaled to 640×360, audio removed, H.264. Shared under CC BY-SA 4.0 |
| `structure_from_motion/images/korno/korno_01.jpg` … `korno_08.jpg` | Zbytovsky, "Photogrammetry dataset of Korno climbing rock" | CC0 | https://commons.wikimedia.org/wiki/File:Photogrammetry_dataset_of_Korno_climbing_rock_01.jpg (… `_08.jpg`) | 1280 px Commons thumbnail resized to 1000 px wide, JPEG quality 65 |
| `dpm_detection/pedestrians_dalhousie.jpg` | Wilfredo Rodríguez (Wilfredor) | CC0 | https://commons.wikimedia.org/wiki/File:Pedestrians_crossing_rue_Dalhousie,_Quebec_City_01.jpg | 1280 px thumbnail resized to 800 px wide |
| `dpm_detection/cyclist_quebec.jpg` | Wilfredo Rodríguez (Wilfredor) | CC0 | https://commons.wikimedia.org/wiki/File:Cyclist_crossing_a_street,_Quebec_City.jpg | 1280 px thumbnail resized to 800 px wide |
| `dpm_detection/cars_honore_mercier.jpg` | Wilfredo Rodríguez (Wilfredor) | CC0 | https://commons.wikimedia.org/wiki/File:Avenue_Honor%C3%A9-Mercier_in_winter,_Quebec_City.jpg | 1280 px thumbnail resized to 800 px wide |
| `dpm_detection/regent_street.jpg` | Jules Verne Times Two | CC BY-SA 4.0 | https://commons.wikimedia.org/wiki/File:People_walking_at_Regent_Street_on_a_car-free_day,_London,_United_Kingdom_julesvernex2.jpg | 1280 px thumbnail resized to 800 px wide; this adapted image is shared under CC BY-SA 4.0 |


### Per-example sample images (added in the 2026 update)

| File | Source | Author | Licence | Changes |
|---|---|---|---|---|
| `loading_opencvjs/balloon_moon.jpg` | https://commons.wikimedia.org/wiki/File:Hot_air_balloon_and_moon.jpg | Tomascastelazo | CC BY-SA 3.0 | resized |
| `loading_opencvjs/lighthouse.jpg` | https://commons.wikimedia.org/wiki/File:Point_Cabrillo_Lighthouse,_on_an_early_morning_in_February.jpg | Frank Schulenburg | CC BY-SA 3.0 | resized |
| `reading_writing_img_video/macaw.jpg` | https://commons.wikimedia.org/wiki/File:Scarlet_macaw_(Ara_macao_cyanopterus)_Copan.jpg | Charles J. Sharp | CC BY-SA 4.0 | resized |
| `reading_writing_img_video/trackbar_a.jpg` | https://commons.wikimedia.org/wiki/File:Price_Building_illuminated_at_night_in_Quebec_City.jpg | Wilfredo Rodríguez (Wilfredor) | CC0 | cropped 4:3, resized |
| `reading_writing_img_video/trackbar_b.jpg` | https://commons.wikimedia.org/wiki/File:Chateau_Frontenac_illuminated_at_night_in_Quebec_City.jpg | Wilfredo Rodríguez (Wilfredor) | CC0 | cropped 4:3, resized |
| `region_of_interest/ladybird.jpg` | https://commons.wikimedia.org/wiki/File:Coccinella_septempunctata_on_the_leaf_-_1.jpg | KKPCW (Kyu3) | CC BY-SA 4.0 | resized |
| `arithmetic_operations_on_images/add_fireworks.jpg` | https://commons.wikimedia.org/wiki/File:Celebration_Fireworks_In_The_Black_Night_Sky.jpg | Uk2108 | CC BY-SA 4.0 | cropped 3:2, resized |
| `arithmetic_operations_on_images/add_city.jpg` | https://commons.wikimedia.org/wiki/File:Minato_City,_Tokyo,_Japan_(Night).jpg | David Kernan | CC BY 4.0 | cropped 3:2, resized |
| `arithmetic_operations_on_images/sub_after.jpg`, `sub_before.jpg` | https://commons.wikimedia.org/wiki/File:DECam_observations_before-after_supernova_SN_2026ahvu_(noirlab2628c).jpg | Dark Energy Survey/DOE/FNAL/DECam/CTIO/NOIRLab/NSF/AURA (processing M. Zamani & D. de Martin, NSF NOIRLab) | CC BY 4.0 | panels split, aligned, cropped, resized; label removed |
| `arithmetic_operations_on_images/blend_a.jpg` | https://commons.wikimedia.org/wiki/File:Hong_Kong_skyscrapers_in_a_night_of_typhoon.jpg | Wilfredo Rodríguez (Wilfredor) | CC0 | cropped 3:2, resized |
| `arithmetic_operations_on_images/blend_b.jpg` | https://commons.wikimedia.org/wiki/File:New_York_City_at_night_HDR.jpg | Paulo Barcellos Jr. | CC BY-SA 2.0 | cropped 3:2, resized |
| `arithmetic_operations_on_images/bitwise_photo.jpg` | https://commons.wikimedia.org/wiki/File:2016-11-13_01_Kjeungskj%C3%A6r_Lighthouse,_S%C3%B8r-Tr%C3%B8ndelag,_Norway.jpg | Gordon Leggett | CC BY-SA 4.0 | cropped 3:2, resized |
| `background_removal/grabcut_cat.jpg` | https://commons.wikimedia.org/wiki/File:Fat_Cat_(5003912406).jpg | allen watkin from London, UK | CC BY-SA 2.0 | resized |
| `template_matching/template_eggs.jpg`, `template_eggs_yolk.jpg` | https://commons.wikimedia.org/wiki/File:Egg_cartons_with_chicken_eggs_03.jpg | Krzysztof Golik | CC BY-SA 4.0 | resized; template cut from it |
| `template_matching/multi_stamps.jpg`, `multi_stamps_face.jpg` | https://commons.wikimedia.org/wiki/File:Sheet_of_women%27s_suffrage_stamps_in_Missouri,_1914.png | unknown (1914) | public domain (PD-US-expired) | resized, JPEG; template cut from it |
| `rectangle_detection_doc_scanner/rect_paper_grey_desk.jpg`, `rect_patent_pink_desk.jpg`, `rect_paper_wood_desk.jpg`, `scan_letter.jpg`, `scan_article.jpg` | SmartDoc 2015 Challenge 1, https://github.com/jchazalon/smartdoc15-ch1-dataset v2.0.0 (background02/paper001 f50, background03/patent005 f50, background01/paper003 f40, background02/letter004 f50, background02/paper005 f40) | J.-C. Burie, J. Chazalon, M. Coustaty, S. Eskenazi, M. M. Luqman, M. Mehri, N. Nayef, J.-M. Ogier, S. Prum, M. Rusiñol (ICDAR 2015) | CC BY 4.0 | cropped around the page, 800×600 |
| `reading_writing_img_video/goldfish_tank.mp4` | https://commons.wikimedia.org/wiki/File:Goldfish_in_a_tank.webm | Jelene Morris, "Goldfish in a tank" | CC BY 2.0 | cut 2–12 s, 640×480, H.264, audio removed |
| `camshift_tracking/pendulum_ball.mp4` | https://commons.wikimedia.org/wiki/File:Blocked-pendulum-slow-motion.webm | MikeRun, "Blocked pendulum slow motion" | CC BY-SA 4.0 (this adapted clip is shared under CC BY-SA 4.0) | cut 3.6–13.6 s, cropped 4:3, 640×480, H.264, audio removed |
| `aruco_markers/aruco_sheet_on_table.jpg` | https://commons.wikimedia.org/wiki/File:Handcraft_Vintage_Wooden_Table_(46307576835).jpg | Markus Spiske (table photo); DICT_4X4_100 marker sheet rendered for this repository | CC0 | marker sheet rendered in perspective onto the photo, cropped, 960 px wide |
| `rapid_3d_tracking/table_planks.jpg` | https://commons.wikimedia.org/wiki/File:Weatherworn_planks_on_top_of_wooden_table.jpg | W.carter | CC0 | cropped 4:3, 640×480 |
| `image_tracking/desk_leather_top.jpg` | https://commons.wikimedia.org/wiki/File:Ladies_Mahogany_Leather_Top_Desk-top_view.jpg | Tangerineduel, "Ladies Mahogany Leather Top Desk-top view" | CC BY-SA 4.0 (this adapted image is shared under CC BY-SA 4.0) | cropped 4:3, 640×480 |
| `curved_image_tracking/label_proverbs.jpg` (also in `printable_label_can.pdf`, `printable_label_bottle.pdf` and `cylinder_label.mp4`) | https://commons.wikimedia.org/wiki/File:Pieter_Brueghel_the_Elder_-_The_Dutch_Proverbs_-_Google_Art_Project.jpg | Pieter Bruegel the Elder, "Netherlandish Proverbs" (1559); scan Google Art Project | public domain | horizontal band cropped from the 3840 px thumbnail, 1120×640 (14 × 8 cm label) |
| `curved_image_tracking/cylinder_label.mp4` (desk surface) | https://commons.wikimedia.org/wiki/File:Natural_walnut_veneer_diff_8k_(JPG).jpg (Poly Haven, https://polyhaven.com/a/natural_walnut_veneer) | Poly Haven: Rico Cilliers and Dario Barresi (processing), Charlotte Baglioni and Jenelle van Heerden (scanning), Dimitrios Savva, Amal Kumar, Rob Tuytel; "Natural Walnut Veneer" | CC0 | 3840 px thumbnail used as the tiled desk texture of the rendered scene |
| `curved_image_tracking/cylinder_label.mp4`, `cylinder_label_gt.json`, `printable_label_can.pdf`, `printable_label_bottle.pdf` | own work, rendered by `tools/asset_generators/curved_label_gen.py` from the two images above | this repository | MIT (repository licence); the painting and texture keep their PD / CC0 status | — |
| `arithmetic_operations_on_images/bitwise_logo.png`, `shape_detect_matching/shapes_sheet.jpg`, `bubble_sheet_grading_paper/sheet1.jpg` … `sheet5.jpg` | own work, generated by `tools/asset_generators/*.py` | this repository | MIT (repository licence) | — |

### Flight Dynamics and Control Lab, George Washington University (BSD-3-Clause, licence text in `third_party_licenses/BSD-3-Clause-fdcl-gwu-aruco-markers.txt`)

| File in this repo | Original | Changes |
|---|---|---|
| `aruco_markers/aruco_card_fdcl.mp4` | `test_data/test_video.mp4` from https://github.com/fdcl-gwu/aruco-markers, (c) 2021 Flight Dynamics and Control Lab | cut 4–14 s, 1920×1080 → 640×360, H.264, audio removed |

### Pexels (Pexels License, https://www.pexels.com/license/: free to use and modify; credited here anyway)

| File in this repo | Author | Title / source | Changes |
|---|---|---|---|
| `invisibility_cloak/london_bus.mp4` | George Morina | "People and traffic on busy London street", https://www.pexels.com/video/people-and-traffic-on-busy-london-street-5330910/ | 9.5 s excerpt from 11.0 s, scaled 960×540 → 640×360, re-encoded H.264, audio removed |

### Gallery thumbnails

`thumbs/*.jpg` are screenshots of the demos, made by `tools/thumbnails.mjs`. Each one shows that demo's sample media, credited above, and the same licence and attribution apply to it (for example, a thumbnail of a CC BY-SA 4.0 clip is shared under CC BY-SA 4.0).

### Original repository assets

Still in use from before the 2026 update: `qr_code_reading/code.png`.

## Licence of the bundled OpenCV build

`rapid_3d_tracking/opencv_rapid.js` is a modified build of OpenCV 4.10.0 and opencv_contrib 4.10.0 (Apache-2.0). Its licence and copyright notices are in `rapid_3d_tracking/LICENSE-OpenCV.txt` and `rapid_3d_tracking/COPYRIGHT-OpenCV.txt`. Modifications: the `rapid`, `rgbd` (LINEMOD through a small wrapper class, plus the depth-processing API) and `dpm` (through a small wrapper class) modules and extra calib3d functions were added to the JavaScript bindings, and the build files were patched as described in `custom_opencv_build/README.md`. Built with `OPENCV_ENABLE_NONFREE=OFF`: rgbd's KinectFusion family (patented) is not compiled, and the ICP odometries (`ICPOdometry`, `RgbdICPOdometry`, `FastICPOdometry`; depth-map ICP camera tracking is claimed by US8401242B2) are not exported.

The LINEMOD code and the rgbd depth code (normals, planes, depth cleaner, depthTo3d, registerDepth, odometry) in the bundled build come from opencv_contrib's `rgbd` module (BSD licence, Willow Garage); its licence text is in `rapid_3d_tracking/LICENSE-rgbd-linemod-WillowGarage.md`. The `cv.LinemodJS` wrapper (`custom_opencv_build/linemod_js/`) was written for this repository. `rgbd/src/odometry.cpp` and `utils.cpp` are also under the BSD licence of Anatoly Baksheev (opencv_contrib's `LICENSE_KinectFusion.md`, a copyright licence; the KinectFusion algorithm is not in the build): `rapid_3d_tracking/LICENSE-rgbd-KinectFusion-Baksheev.md`.

The `dpm` module (Deformable Part-based Models, Felzenszwalb et al., TPAMI 2010; cascade detection after Felzenszwalb, Girshick & McAllester, CVPR 2010) is under OpenCV's 3-clause BSD licence (Copyright (C) 2015, Itseez Inc.): `rapid_3d_tracking/LICENSE-dpm-Itseez.md`. The `cv.DPMJS` wrapper (`custom_opencv_build/dpm_js/`) was written for this repository. Trained models are not part of the build; they are loaded at run time (see the pages that use them for their source and licence).
