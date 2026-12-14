# Data for the DPM detection example

## Model files (DPM star-cascade models, OpenCV `dpm` module XML format)

| File | Size | Source | Licence | Changes |
|---|---|---|---|---|
| `inriaperson.xml` | 271 KB | opencv_extra `testdata/cv/dpm/VOC2007_Cascade/inriaperson.xml` (commit 0d127cd3, added 2015 by the `dpm` module author, commit bf14b691) | MIT (voc-release5), see below | none |
| `person.xml` | 767 KB | same folder, `person.xml` | MIT (voc-release5) | none |
| `car.xml` | 741 KB | same folder, `car.xml` | MIT (voc-release5) | none |
| `bicycle.xml` | 808 KB | same folder, `bicycle.xml` | MIT (voc-release5) | none |

Origin: opencv_extra `testdata/cv/dpm/convert_models_voc2007.m` and `mat2opencvxml.m` show that these XML files were made
by running voc-release5's `cascade_model` (threshold -0.5, PCA 5) on the pretrained `VOC2007/*_final.mat` and
`INRIA/inriaperson_final.mat` models and writing them out as OpenCV XML. Those `.mat` models are part of
voc-release5 (P. Felzenszwalb, R. Girshick, D. McAllester, D. Ramanan), https://github.com/rbgirshick/voc-dpm,
whose README states the distribution contains the pretrained PASCAL VOC 2007 and INRIA Person models and whose
`COPYING` file is the MIT licence. The MIT notice is in `third_party_licenses/MIT-rbgirshick-voc-dpm.txt`.
opencv_extra itself has no licence file (treated, as elsewhere in this repo, as OpenCV project data under Apache-2.0).
The VOC 2007 models were trained on PASCAL VOC 2007 trainval; the INRIA model on the INRIA Person dataset.
Citation requested by voc-release5: P. Felzenszwalb, R. Girshick, D. McAllester, D. Ramanan, "Object Detection with
Discriminatively Trained Part Based Models", IEEE TPAMI 32(9), 2010; cascade: Felzenszwalb, Girshick, McAllester,
"Cascade Object Detection with Deformable Part Models", CVPR 2010.

## Test photos (Wikimedia Commons; licence checked on each file page's wikitext)

| File | Size | Author | Licence | Source | Changes |
|---|---|---|---|---|---|
| `pedestrians_dalhousie.jpg` | 800×533, 116 KB | Wilfredo Rodríguez (Wilfredor), "Pedestrians crossing rue Dalhousie, Quebec City 01" (2025) | CC0 1.0 (`{{self\|cc-zero}}`) | https://commons.wikimedia.org/wiki/File:Pedestrians_crossing_rue_Dalhousie,_Quebec_City_01.jpg | 1280 px Commons thumbnail resized to 800 px wide, JPEG q85 |
| `cyclist_quebec.jpg` | 800×508, 141 KB | Wilfredo Rodríguez (Wilfredor), "Cyclist crossing a street, Quebec City" (2022) | CC0 1.0 (`{{self\|cc-zero}}`) | https://commons.wikimedia.org/wiki/File:Cyclist_crossing_a_street,_Quebec_City.jpg | same |
| `cars_honore_mercier.jpg` | 800×537, 152 KB | Wilfredo Rodríguez (Wilfredor), "Avenue Honoré-Mercier in winter, Quebec City" (2019) | CC0 1.0 (`{{self\|cc-zero}}`) | https://commons.wikimedia.org/wiki/File:Avenue_Honor%C3%A9-Mercier_in_winter,_Quebec_City.jpg | same |
| `regent_street.jpg` | 800×553, 79 KB | Jules Verne Times Two (User:Julesvernex2), "People walking at Regent Street on a car-free day, London, United Kingdom" (2016) | CC BY-SA 4.0 (this resized copy is shared under CC BY-SA 4.0) | https://commons.wikimedia.org/wiki/File:People_walking_at_Regent_Street_on_a_car-free_day,_London,_United_Kingdom_julesvernex2.jpg | same |

The Regent Street file page carries a "personality rights" notice (identifiable people in a public street);
use is fine for this demo but the image should not be used to suggest endorsement.
None of the photos is already in this repository (checked by MD5 and by source).
