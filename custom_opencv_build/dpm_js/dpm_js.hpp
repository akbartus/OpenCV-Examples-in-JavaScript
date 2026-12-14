// DPMJS: a small JavaScript-friendly wrapper around cv::dpm::DPMDetector (opencv_contrib/dpm).
//
// Why a wrapper? DPMDetector::create() takes model *file names* (std::vector<std::string>) and detect()
// fills a std::vector<DPMDetector::ObjectDetection>; neither can be bound by the OpenCV.js generator
// (embind). This class takes the model XML as text, writes it into Emscripten's in-memory file system
// itself (so the page needs no FS API), and returns the detections as a plain Mat.
//
// Built into opencv.js by ../build.sh: copied into the dpm module of the build tree as
// include/opencv2/dpm/dpm_js.hpp (and dpm_js.cpp into src/); the module gets "WRAP python js".
//
// Exceptions are disabled in this opencv.js build (a failed CV_Assert / CV_Error aborts the call with a
// RuntimeError), so the methods check their inputs and return false / an empty Mat instead.
//
// Licence: Apache-2.0 (same as OpenCV).
#ifndef OPENCV_DPM_JS_HPP
#define OPENCV_DPM_JS_HPP

#include "opencv2/core.hpp"
#include "opencv2/dpm.hpp"

namespace cv {

class CV_EXPORTS_W DPMJS
{
public:
    CV_WRAP DPMJS();

    /** Add a cascade model (the XML text of e.g. opencv_extra testdata/cv/dpm/VOC2007_Cascade/inriaperson.xml).
     * The text is written to /dpm_js/ in the in-memory file system. The detector is (re)built lazily by
     * build() / the next detect().
     * @return false if className is empty or the text does not look like a DPM cascade model
     *         (an <opencv_storage> document with SBin, Interval, NumComponents, RootFilters, PartFilters, ...).
     * Note: a model that passes this check but is truncated or corrupt still aborts in OpenCV's XML parser. */
    CV_WRAP bool addModel(const String& className, const String& xmlText);

    /** Load all added models into a cv::dpm::DPMDetector. Returns false when there are no models. */
    CV_WRAP bool build();

    /** Detect objects of all classes.
     * @param image 8-bit, 1, 3 (RGB or BGR, the HOG features do not care) or 4 (RGBA) channels. It is not modified.
     * @return CV_32F Nx6: [x, y, width, height, score, classIndex] per detection (after OpenCV's non-maximum
     *         suppression, per class), sorted by score, best first. Empty if no detection, no model, or the image
     *         is smaller than minImageSize() on its shorter side. */
    CV_WRAP Mat detect(const Mat& image);

    /** Smallest min(width, height) that every model accepts (DPM needs a feature pyramid of at least
     * 'Interval' levels: about 75 px for the VOC2007 cascades). 0 if no model. */
    CV_WRAP int minImageSize() const;

    CV_WRAP int numModels() const;
    CV_WRAP String classNameAt(int index) const;
    /** Remove all models. */
    CV_WRAP void clear();

private:
    Ptr<dpm::DPMDetector> detector_;
    std::vector<std::string> files_, names_;
    std::vector<int> minSizes_;
    bool dirty_;
};

} // namespace cv

#endif
