// LinemodJS: a small JavaScript-friendly wrapper around cv::linemod (opencv_contrib/rgbd).
//
// Why a wrapper? The OpenCV.js binding generator (embind) cannot bind the linemod API directly:
// Detector::match() fills a std::vector<linemod::Match> (no embind vector type for it), addTemplate()
// takes the sources as std::vector<Mat> plus a Rect* output, and the modalities are
// std::vector<Ptr<Modality>>. This class exposes the color-gradient detector (getDefaultLINE(), no depth)
// with plain Mat / int / float / String arguments only, so the generator can bind it like any other class.
//
// Built into opencv.js by ../build.sh: the file is copied into the rgbd module of the build tree as
// include/opencv2/rgbd/linemod_js.hpp (and linemod_js.cpp into src/) and the module gets "WRAP python js".
//
// Exceptions are disabled in this opencv.js build (a failed CV_Assert aborts the whole call with a
// RuntimeError), so every method validates its inputs and returns an empty result instead of asserting.
//
// Licence: Apache-2.0 (same as OpenCV).
#ifndef OPENCV_RGBD_LINEMOD_JS_HPP
#define OPENCV_RGBD_LINEMOD_JS_HPP

#include "opencv2/core.hpp"
#include "opencv2/rgbd/linemod.hpp"

namespace cv {

class CV_EXPORTS_W LinemodJS
{
public:
    /** Color-gradient LINE detector (same defaults as cv::linemod::getDefaultLINE()).
     * @param weakThreshold   gradient magnitude below which pixels are ignored (default 10)
     * @param numFeatures     gradient features per template, 1..63 (default 63)
     * @param strongThreshold gradient magnitude for template features (default 55)
     * @param T0, T1          spreading / sampling step at pyramid level 0 and 1 (default 5, 8)
     */
    CV_WRAP LinemodJS(float weakThreshold = 10.f, int numFeatures = 63, float strongThreshold = 55.f,
                      int T0 = 5, int T1 = 8);

    /** Add one template. image: 8-bit, 1/3/4 channels; mask: 8-bit (any non-zero = object), same size.
     * @return the template id inside classId, or -1 when the template has too few gradient features. */
    CV_WRAP int addTemplate(const Mat& image, const Mat& mask, const String& classId);

    /** Match all templates. threshold: similarity percent (0..100), e.g. 80.
     * @return CV_32F matrix, one row per match, best first, at most maxMatches rows:
     *         [x, y, similarity, templateId, classIndex]. (x, y) is where the top-left corner of the
     *         template's bounding box (see getTemplateInfo) lands in the image. Empty when no match. */
    CV_WRAP Mat match(const Mat& image, float threshold, int maxMatches = 10);

    /** [bbX, bbY, bbWidth, bbHeight, numFeatures, pyramidLevels] (CV_32F, 1x6) of a template.
     * bb* is the template's bounding box in the image it was trained from. Empty if the id is invalid. */
    CV_WRAP Mat getTemplateInfo(const String& classId, int templateId) const;

    /** Level-0 gradient features of a template as CV_32S Nx3 [x, y, label] (relative to the bounding box). */
    CV_WRAP Mat getTemplateFeatures(const String& classId, int templateId) const;

    /** Color-coded quantized gradient orientations of an image (what LINE "sees"), CV_8UC3. */
    CV_WRAP Mat quantize(const Mat& image) const;

    CV_WRAP int numTemplates() const;
    CV_WRAP int numTemplatesOf(const String& classId) const;
    CV_WRAP int numClasses() const;
    CV_WRAP String classIdAt(int index) const;
    /** Images are padded internally to a multiple of this (lcm of T_l * 2^l over the pyramid levels). */
    CV_WRAP int paddingMultiple() const { return padMultiple_; }
    /** Remove all templates. */
    CV_WRAP void clear();

private:
    bool toBGR(const Mat& src, Mat& dst) const;
    void pad(const Mat& src, Mat& dst, int borderType) const;

    Ptr<linemod::Detector> detector_;
    float weak_, strong_;
    int numFeatures_, T0_, T1_, padMultiple_;
    int maxTemplateW_, maxTemplateH_;
    std::map<String, std::vector<Rect> > boxes_;
};

} // namespace cv

#endif
