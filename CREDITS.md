# Credits and licences

The example code is released under the repository's [LICENSE](LICENSE). Below are the third-party libraries, models,
images and videos the examples use, with their authors, sources, licences and changes. If you reuse an asset, keep its
credit.

## Libraries

- **OpenCV.js 4.10.0**: Apache-2.0, https://docs.opencv.org/4.10.0/opencv.js. Used by all examples.
- **Custom OpenCV.js build** (`rapid_3d_tracking/opencv_rapid.js`): OpenCV 4.10.0 and opencv_contrib 4.10.0 with the
  `rapid`, `rgbd` and `dpm` modules and extra calib3d functions added. Apache-2.0; parts of `rgbd` and `dpm` are also
  BSD. See "Bundled OpenCV build" below.
- **three.js 0.170.0** with GLTFLoader and OrbitControls: MIT, https://threejs.org, loaded from jsDelivr.
- **Tesseract.js 5.1.1** with its core (tesseract.js-core, a WebAssembly build of Tesseract OCR) and its `eng`
  language data: Apache-2.0, https://github.com/naptha/tesseract.js, loaded from jsDelivr.
- **Roboto** and **Roboto Mono** fonts: SIL Open Font License 1.1,
  https://fonts.google.com/specimen/Roboto, https://fonts.google.com/specimen/Roboto+Mono, loaded from Google Fonts.

## Methods and ideas

- RAPID, OLS and GOS trackers: OpenCV contrib `rapid` module (Pavel Rojtberg, Apache-2.0), after Harris & Stennett, BMVC 1990;
  Wuest et al., ISVC 2005; Seo et al., TVCG 2014.
- Invisibility cloak calibration box and hue statistics: idea from
  [madebyparth/invisibility-cloak](https://github.com/madebyparth/invisibility-cloak) (MIT), re-implemented in JavaScript.
- Bubble sheet grading: method after the PyImageSearch OMR tutorial (Adrian Rosebrock).

## Models

- `number_plate_recognition/haarcascade_russian_plate_number.xml`: OpenCV, Apache-2.0, `data/haarcascades`. Unchanged.
- `assets/video/box.ply` (cookie box mesh): OpenCV, Apache-2.0,
  `samples/cpp/tutorial_code/calib3d/real_time_pose_estimation/Data`. Unchanged.
- `assets/models/Fox.glb`: Khronos glTF Sample Assets,
  https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/Fox. Model by PixelMannen (CC0); rigging and
  animation by tomkranis (CC BY 4.0); glTF conversion by @AsoboStudio and @scurest (CC BY 4.0). Unchanged.
- `dpm_detection/inriaperson.xml`, `person.xml`, `car.xml`, `bicycle.xml`: from opencv_extra
  `testdata/cv/dpm/VOC2007_Cascade/`, converted by the OpenCV project from the voc-release5 models of P. Felzenszwalb,
  R. Girshick, D. McAllester and D. Ramanan (https://github.com/rbgirshick/voc-dpm). MIT. Unchanged.

## Images and videos

### OpenCV project (Apache-2.0)

From https://github.com/opencv/opencv (`samples/data` unless stated):

- `assets/video/box.mp4`: `samples/cpp/tutorial_code/calib3d/real_time_pose_estimation/Data/box.mp4`. Re-encoded,
  audio removed.
- `assets/video/box_reference.jpg`: same folder, `resized_IMG_3875.JPG`. Renamed.
- `image_tracking/box_top.jpg`, `textured_3d_tracking/box_side_long.jpg`, `box_side_short.jpg`: box faces
  perspective-rectified from `resized_IMG_3875.JPG`.
- `background_removal/vtest.mp4`: `vtest.avi`. Converted to MP4.
- `image_tracking/graf1.jpg`: `graf1.png`. Converted to JPEG, resized.
- `deformable_tracking/butterfly_target.jpg`: `butterfly.jpg`. Re-saved.
- `deformable_tracking/synth_background.jpg`: `leuvenA.jpg`. Resized.
- `rapid_3d_tracking/fruits_label.jpg`: `fruits.jpg`. Resized.
- `camera_calibration/samples/left01.jpg` … `left14.jpg`: same names. Unchanged.
- `structure_from_motion/images/synthetic/tex_*.jpg`: `graf1.png`, `building.jpg`, `fruits.jpg`, `starry_night.jpg`,
  `board.jpg`. Resized.

From opencv_contrib (Apache-2.0):

- `structure_from_motion/images/sagrada/resized_IMG_2889.jpg` … `2892.jpg`: `modules/sfm/samples/data/images`.
  Unchanged.

From opencv_extra test data (published by the OpenCV project):

- `panorama_stitching/images/boat1.jpg` … `boat3.jpg`, `budapest1.jpg` … `budapest4.jpg`: `testdata/stitching`. Boat
  images resized.

### Datasets

- `rectangle_detection_doc_scanner/document_video.mp4`, `document_video_gt.json`, `rect_paper_grey_desk.jpg`,
  `rect_patent_pink_desk.jpg`, `rect_paper_wood_desk.jpg`, `scan_letter.jpg`, `scan_article.jpg`: SmartDoc 2015
  Challenge 1, https://github.com/jchazalon/smartdoc15-ch1-dataset, CC BY 4.0. Frames joined into a video and cropped
  or resized; corner annotations scaled. Citation: J.-C. Burie, J. Chazalon, M. Coustaty, S. Eskenazi, M. M. Luqman,
  M. Mehri, N. Nayef, J.-M. Ogier, S. Prum and M. Rusiñol, "ICDAR2015 Competition on Smartphone Document Capture and
  OCR (SmartDoc)", ICDAR 2015.
- `rgbd_processing/rgb/*.jpg`, `depth/*.png`, `frames.json`: TUM RGB-D benchmark,
  `rgbd_dataset_freiburg3_long_office_household`, https://cvg.cit.tum.de/data/datasets/rgbd-dataset, CC BY 4.0. 120
  frames, resized to 320×240, poses collected into JSON (`tools/asset_generators/tum_rgbd_subset.py`). Citation:
  J. Sturm, N. Engelhard, F. Endres, W. Burgard and D. Cremers, "A Benchmark for the Evaluation of RGB-D SLAM Systems",
  IROS 2012.
- `structure_from_motion/images/church/DJI_*.jpg`: Shahriar Shahrabi, Tyrol Church Photogrammetry Dataset,
  https://github.com/IRCSS/Tyrol-Church-Photogrammetry-Dataset, CC BY 4.0. Resized.

### Open-source projects

- `lane_tracking/solidWhiteRight.mp4`, `solidYellowLeft.mp4`: Udacity,
  https://github.com/udacity/CarND-LaneLines-P1, MIT. Second clip re-encoded.
- `aruco_markers/aruco_5x5_sheet.mp4`: Tangent-H, https://github.com/TangentH/AR-Gallery, MIT. Resized, re-encoded,
  audio removed.
- `qr_code_reading/qr_sheet.mp4`: Temuge Batpurev, https://github.com/TemugeB/QR_code_orientation_OpenCV, MIT.
  Re-encoded.
- `aruco_markers/aruco_card_fdcl.mp4`: Flight Dynamics and Control Lab, George Washington University,
  https://github.com/fdcl-gwu/aruco-markers, BSD-3-Clause. Cut, resized, re-encoded, audio removed.

The MIT and BSD licence texts are in `third_party_licenses/`.

### Wikimedia Commons

- `number_plate_recognition/images/moskvich_snow.jpg`: Artyom Svetlov, CC BY 4.0,
  https://commons.wikimedia.org/wiki/File:Auto_Moskvich-412-028_(Izh)_Bolotnikovskaya_Street_53,_Moscow_Bolotnikovskaya_Street_53,_Moscow_%D0%A0193%D0%A1%D0%A1177_2025-02_1141.JPG.
  Resized.
- `number_plate_recognition/images/moskvitch_parking.jpg`: Artyom Svetlov, CC BY 4.0,
  https://commons.wikimedia.org/wiki/File:Auto_Moskvitch_2140_Moscow_Otkrytoye_Highway_%D0%92583%D0%90%D0%9D777_2014-06_1404053276.JPG.
  Resized.
- `number_plate_recognition/images/toyota_front.jpg`: Rakoon, CC0,
  https://commons.wikimedia.org/wiki/File:4373_Russian_license_plate_Toyota_car.jpg. Resized.
- `deformable_tracking/flag_mexico.mp4`, `flag_mexico_frame_ref.jpg`: Diegoromch, "Bandera de México ondeante",
  CC BY-SA 4.0, https://commons.wikimedia.org/wiki/File:Bandera_de_M%C3%A9xico_ondeante.webm. Cropped, resized,
  re-encoded, one frame rectified; shared under CC BY-SA 4.0.
- `shape_detect_matching/shapes_montessori.mp4`: Nelly Coroir, "2.2.4. Vie sensorielle premier tiroir de géométrie",
  CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:2.2.4._Vie_sensorielle_premier_tiroir_de_g%C3%A9om%C3%A9trie.webm. Trimmed,
  resized, audio removed; shared under CC BY-SA 4.0.
- `structure_from_motion/images/korno/korno_01.jpg` … `korno_08.jpg`: Zbytovsky, "Photogrammetry dataset of Korno
  climbing rock", CC0, https://commons.wikimedia.org/wiki/File:Photogrammetry_dataset_of_Korno_climbing_rock_01.jpg
  (… `_08.jpg`). Resized.
- `dpm_detection/pedestrians_dalhousie.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Pedestrians_crossing_rue_Dalhousie,_Quebec_City_01.jpg. Resized.
- `dpm_detection/cyclist_quebec.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Cyclist_crossing_a_street,_Quebec_City.jpg. Resized.
- `dpm_detection/cars_honore_mercier.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Avenue_Honor%C3%A9-Mercier_in_winter,_Quebec_City.jpg. Resized.
- `dpm_detection/regent_street.jpg`: Jules Verne Times Two, CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:People_walking_at_Regent_Street_on_a_car-free_day,_London,_United_Kingdom_julesvernex2.jpg.
  Resized; shared under CC BY-SA 4.0.
- `loading_opencvjs/balloon_moon.jpg`: Tomascastelazo, CC BY-SA 3.0,
  https://commons.wikimedia.org/wiki/File:Hot_air_balloon_and_moon.jpg. Resized.
- `loading_opencvjs/lighthouse.jpg`: Frank Schulenburg, CC BY-SA 3.0,
  https://commons.wikimedia.org/wiki/File:Point_Cabrillo_Lighthouse,_on_an_early_morning_in_February.jpg. Resized.
- `reading_writing_img_video/macaw.jpg`: Charles J. Sharp, CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Scarlet_macaw_(Ara_macao_cyanopterus)_Copan.jpg. Resized.
- `reading_writing_img_video/trackbar_a.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Price_Building_illuminated_at_night_in_Quebec_City.jpg. Cropped, resized.
- `reading_writing_img_video/trackbar_b.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Chateau_Frontenac_illuminated_at_night_in_Quebec_City.jpg. Cropped, resized.
- `reading_writing_img_video/goldfish_tank.mp4`: Jelene Morris, "Goldfish in a tank", CC BY 2.0,
  https://commons.wikimedia.org/wiki/File:Goldfish_in_a_tank.webm. Cut, resized, audio removed.
- `region_of_interest/ladybird.jpg`: KKPCW (Kyu3), CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Coccinella_septempunctata_on_the_leaf_-_1.jpg. Resized.
- `arithmetic_operations_on_images/add_fireworks.jpg`: Uk2108, CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Celebration_Fireworks_In_The_Black_Night_Sky.jpg. Cropped, resized.
- `arithmetic_operations_on_images/add_city.jpg`: David Kernan, CC BY 4.0,
  https://commons.wikimedia.org/wiki/File:Minato_City,_Tokyo,_Japan_(Night).jpg. Cropped, resized.
- `arithmetic_operations_on_images/sub_before.jpg`, `sub_after.jpg`: Dark Energy Survey/DOE/FNAL/DECam/CTIO/NOIRLab/NSF/AURA
  (processing M. Zamani & D. de Martin, NSF NOIRLab), CC BY 4.0,
  https://commons.wikimedia.org/wiki/File:DECam_observations_before-after_supernova_SN_2026ahvu_(noirlab2628c).jpg.
  Panels split, aligned, cropped, label removed.
- `arithmetic_operations_on_images/blend_a.jpg`: Wilfredo Rodríguez, CC0,
  https://commons.wikimedia.org/wiki/File:Hong_Kong_skyscrapers_in_a_night_of_typhoon.jpg. Cropped, resized.
- `arithmetic_operations_on_images/blend_b.jpg`: Paulo Barcellos Jr., CC BY-SA 2.0,
  https://commons.wikimedia.org/wiki/File:New_York_City_at_night_HDR.jpg. Cropped, resized.
- `arithmetic_operations_on_images/bitwise_photo.jpg`: Gordon Leggett, CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:2016-11-13_01_Kjeungskj%C3%A6r_Lighthouse,_S%C3%B8r-Tr%C3%B8ndelag,_Norway.jpg.
  Cropped, resized.
- `background_removal/grabcut_cat.jpg`: allen watkin, CC BY-SA 2.0,
  https://commons.wikimedia.org/wiki/File:Fat_Cat_(5003912406).jpg. Resized.
- `template_matching/template_eggs.jpg`, `template_eggs_yolk.jpg`: Krzysztof Golik, CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Egg_cartons_with_chicken_eggs_03.jpg. Resized; template cut from it.
- `template_matching/multi_stamps.jpg`, `multi_stamps_face.jpg`: unknown (1914), public domain,
  https://commons.wikimedia.org/wiki/File:Sheet_of_women%27s_suffrage_stamps_in_Missouri,_1914.png. Resized; template
  cut from it.
- `camshift_tracking/pendulum_ball.mp4`: MikeRun, "Blocked pendulum slow motion", CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Blocked-pendulum-slow-motion.webm. Cut, cropped, audio removed; shared under
  CC BY-SA 4.0.
- `aruco_markers/aruco_sheet_on_table.jpg`: table photo by Markus Spiske, CC0,
  https://commons.wikimedia.org/wiki/File:Handcraft_Vintage_Wooden_Table_(46307576835).jpg, with a marker sheet rendered
  onto it. Cropped, resized.
- `rapid_3d_tracking/table_planks.jpg`: W.carter, CC0,
  https://commons.wikimedia.org/wiki/File:Weatherworn_planks_on_top_of_wooden_table.jpg. Cropped, resized.
- `image_tracking/desk_leather_top.jpg`: Tangerineduel, "Ladies Mahogany Leather Top Desk-top view", CC BY-SA 4.0,
  https://commons.wikimedia.org/wiki/File:Ladies_Mahogany_Leather_Top_Desk-top_view.jpg. Cropped, resized; shared under
  CC BY-SA 4.0.
- `curved_image_tracking/label_proverbs.jpg` (also in the printable labels and the rendered video): Pieter Bruegel the
  Elder, "Netherlandish Proverbs" (1559), public domain, Google Art Project scan,
  https://commons.wikimedia.org/wiki/File:Pieter_Brueghel_the_Elder_-_The_Dutch_Proverbs_-_Google_Art_Project.jpg.
  Band cropped.
- Desk surface in `curved_image_tracking/cylinder_label.mp4`: "Natural Walnut Veneer" by the Poly Haven team (Rico
  Cilliers, Dario Barresi, Charlotte Baglioni, Jenelle van Heerden, Dimitrios Savva, Amal Kumar, Rob Tuytel), CC0,
  https://polyhaven.com/a/natural_walnut_veneer (via Wikimedia Commons). Used as a texture.

### Poly Haven (CC0)

Textures of the street in `invisibility_cloak/red_vehicle_street.mp4`, from https://polyhaven.com (CC0), scaled and
tiled:

- "Asphalt 02", Rob Tuytel, https://polyhaven.com/a/asphalt_02
- "Concrete Pavement", Charlotte Baglioni, https://polyhaven.com/a/concrete_pavement
- "Concrete Wall 008", Charlotte Baglioni and Dario Barresi, https://polyhaven.com/a/concrete_wall_008
- "Beige Wall 001", Dimitrios Savva and Rico Cilliers, https://polyhaven.com/a/beige_wall_001
- "Concrete Tile Facade", Charlotte Baglioni, https://polyhaven.com/a/concrete_tile_facade

### Gallery thumbnails

`thumbs/*.jpg` are screenshots of the demos and show the sample media credited above; each keeps the licence and
attribution of the media it shows.

## Bundled OpenCV build

`rapid_3d_tracking/opencv_rapid.js` is a modified build of OpenCV 4.10.0 and opencv_contrib 4.10.0 (Apache-2.0): the
`rapid`, `rgbd` and `dpm` modules and extra calib3d functions were added to the JavaScript bindings, and two small
wrapper classes (`linemod_js/`, `dpm_js/`) were written for this repository. See `custom_opencv_build/` for how it is
built. Licence and copyright notices are next to the file in `rapid_3d_tracking/`:

- `LICENSE-OpenCV.txt`, `COPYRIGHT-OpenCV.txt`: OpenCV, Apache-2.0.
- `LICENSE-rgbd-linemod-WillowGarage.md`: opencv_contrib `rgbd` module, BSD (Willow Garage).
- `LICENSE-rgbd-KinectFusion-Baksheev.md`: `rgbd` odometry and utility sources, BSD (Anatoly Baksheev).
- `LICENSE-dpm-Itseez.md`: opencv_contrib `dpm` module, BSD-3-Clause (Itseez).

The build also contains libraries that OpenCV compiles in from its `3rdparty/` folder, and the Emscripten runtime:

- `LICENSE-protobuf.txt`: Protocol Buffers (Google), BSD-3-Clause, used by the `dnn` model readers.
- `LICENSE-flatbuffers.txt`: FlatBuffers (Google), Apache-2.0, used by the `dnn` TFLite reader.
- `LICENSE-zlib.txt`: zlib (Jean-loup Gailly and Mark Adler), zlib licence.
- `LICENSE-Emscripten.txt`: Emscripten runtime and system libraries, MIT / University of Illinois NCSA.
