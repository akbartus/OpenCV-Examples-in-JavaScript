/* datasets.js - the real photo sets used by index.html and pipeline.html
 *
 *   focal   : initial focal length as a fraction of the longer image side (f_px = focal * max(w, h)),
 *             from EXIF where possible: focal = f35 / 36 mm (35 mm-equivalent focal length / 36 mm frame width)
 *   window  : 0 = match every pair; k = only match photos at most k apart in capture order (faster for many photos)
 *   loop    : the photos go all the way round, so the last photo also neighbours the first one
 *   pipeline: false = not offered on pipeline.html
 * All photos were resized to 1000 px width (JPEG); nothing else was changed.
 */
export const DATASETS = [
    {
        id: 'church', title: 'Church in Rein in Taufers, drone half-orbit (10 photos)', dir: 'images/church/',
        files: ['DJI_0352.jpg', 'DJI_0354.jpg', 'DJI_0356.jpg', 'DJI_0358.jpg', 'DJI_0360.jpg',
                'DJI_0362.jpg', 'DJI_0364.jpg', 'DJI_0366.jpg', 'DJI_0368.jpg', 'DJI_0370.jpg'],
        focal: 0.78, focalNote: 'EXIF: DJI Mavic 2 Pro (Hasselblad L1D-20c), 28 mm equivalent → 28/36 = 0.78',
        window: 3, loop: false,
        credit: 'Shahriar Shahrabi, Rein in Taufers (South Tyrol), captured 14.7.2020, ' +
            '<a href="https://github.com/IRCSS/Tyrol-Church-Photogrammetry-Dataset">Tyrol-Church-Photogrammetry-Dataset</a>, ' +
            '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>. Every 2nd photo of the first half of the orbit (DJI_0352–0370), resized to 1000 px.',
    },
    {
        id: 'korno', title: 'Korno climbing rock, drone (8 photos)', dir: 'images/korno/',
        files: ['korno_01.jpg', 'korno_02.jpg', 'korno_03.jpg', 'korno_04.jpg', 'korno_05.jpg', 'korno_06.jpg', 'korno_07.jpg', 'korno_08.jpg'],
        focal: 0.72, focalNote: 'EXIF: DJI FC9670 at 4.85 mm, 26 mm equivalent → 26/36 = 0.72',
        window: 0, loop: false,
        credit: 'Zbytovsky, <a href="https://commons.wikimedia.org/wiki/Category:Photogrammetry_of_Korno_climbing_rock">Photogrammetry dataset of Korno climbing rock</a> ' +
            '(Wikimedia Commons, photos 01–08), <a href="https://creativecommons.org/publicdomain/zero/1.0/">CC0</a>, resized to 1000 px.',
    },
    {
        id: 'sagrada', title: 'Sagrada Família façade (4 photos)', dir: 'images/sagrada/',
        files: ['resized_IMG_2889.jpg', 'resized_IMG_2890.jpg', 'resized_IMG_2891.jpg', 'resized_IMG_2892.jpg'],
        focal: 1.2, focalNote: 'no EXIF in these files: a guess',
        window: 0, loop: false,
        credit: 'From the <a href="https://github.com/opencv/opencv_contrib/tree/4.x/modules/sfm/samples/data/images">opencv_contrib sfm samples</a> (Apache 2.0).',
    },
];
