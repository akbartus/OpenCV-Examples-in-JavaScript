// LinemodJS: JavaScript-friendly wrapper around cv::linemod (see linemod_js.hpp). Apache-2.0.
#include "precomp.hpp"
#include "opencv2/rgbd/linemod_js.hpp"

namespace cv {

static int gcd_(int a, int b) { while (b) { int t = a % b; a = b; b = t; } return a; }

LinemodJS::LinemodJS(float weakThreshold, int numFeatures, float strongThreshold, int T0, int T1)
    : weak_(weakThreshold), strong_(strongThreshold),
      numFeatures_(std::min(63, std::max(1, numFeatures))),   // similarity() asserts <= 63 features
      T0_(std::max(1, T0)), T1_(std::max(1, T1)),
      maxTemplateW_(0), maxTemplateH_(0)
{
    // linemod asserts that the response maps at level l are divisible by T_l, and the
    // level-1 image is half the size: pad to lcm(T0, 2*T1) (= 80 for the defaults 5, 8).
    int a = T0_, b = 2 * T1_;
    padMultiple_ = a / gcd_(a, b) * b;
    clear();
}

void LinemodJS::clear()
{
    std::vector< Ptr<linemod::Modality> > modalities;
    modalities.push_back(makePtr<linemod::ColorGradient>(weak_, (size_t)numFeatures_, strong_));
    std::vector<int> T;
    T.push_back(T0_);
    T.push_back(T1_);
    detector_ = makePtr<linemod::Detector>(modalities, T);
    boxes_.clear();
    maxTemplateW_ = maxTemplateH_ = 0;
}

// ColorGradient expects a 3-channel 8-bit image.
bool LinemodJS::toBGR(const Mat& src, Mat& dst) const
{
    if (src.empty() || src.depth() != CV_8U || src.dims != 2) return false;
    switch (src.channels())
    {
    case 1: cvtColor(src, dst, COLOR_GRAY2BGR); return true;
    case 3: dst = src; return true;
    case 4: cvtColor(src, dst, COLOR_RGBA2BGR); return true;
    default: return false;
    }
}

void LinemodJS::pad(const Mat& src, Mat& dst, int borderType) const
{
    int m = padMultiple_;
    int padR = (m - src.cols % m) % m, padB = (m - src.rows % m) % m;
    if (padR == 0 && padB == 0) { dst = src; return; }
    copyMakeBorder(src, dst, 0, padB, 0, padR, borderType, Scalar::all(0));
}

int LinemodJS::addTemplate(const Mat& image, const Mat& mask, const String& classId)
{
    Mat bgr;
    if (!toBGR(image, bgr)) return -1;
    if (mask.empty() || mask.depth() != CV_8U || mask.size() != image.size()) return -1;
    Mat m1;
    if (mask.channels() == 1) m1 = mask;
    else if (mask.channels() == 3) cvtColor(mask, m1, COLOR_BGR2GRAY);
    else if (mask.channels() == 4) cvtColor(mask, m1, COLOR_RGBA2GRAY);
    else return -1;
    Mat m8 = m1 > 0;
    if (countNonZero(m8) < 16) return -1;

    Mat img, msk;
    pad(bgr, img, BORDER_REPLICATE);
    pad(m8, msk, BORDER_CONSTANT);

    std::vector<Mat> sources(1, img);
    Rect bb;
    int id = detector_->addTemplate(sources, classId, msk, &bb);
    if (id < 0) return -1;
    std::vector<Rect>& boxes = boxes_[classId];
    if ((int)boxes.size() <= id) boxes.resize(id + 1);
    boxes[id] = bb;
    maxTemplateW_ = std::max(maxTemplateW_, bb.width);
    maxTemplateH_ = std::max(maxTemplateH_, bb.height);
    return id;
}

Mat LinemodJS::match(const Mat& image, float threshold, int maxMatches)
{
    Mat bgr, img;
    if (detector_->numTemplates() == 0 || !toBGR(image, bgr)) return Mat();
    pad(bgr, img, BORDER_REPLICATE);
    // A template larger than the image would give a negative search span.
    if (img.cols < maxTemplateW_ + padMultiple_ || img.rows < maxTemplateH_ + padMultiple_) return Mat();

    std::vector<Mat> sources(1, img);
    std::vector<linemod::Match> matches;
    detector_->match(sources, threshold, matches);

    // Matches near the right border can wrap around (documented in linemod.cpp): drop those.
    std::vector<String> ids = detector_->classIds();
    int n = 0;
    Mat out(std::min((int)matches.size(), std::max(0, maxMatches)), 5, CV_32F);
    for (size_t i = 0; i < matches.size() && n < out.rows; ++i)
    {
        const linemod::Match& m = matches[i];
        std::map<String, std::vector<Rect> >::const_iterator it = boxes_.find(m.class_id);
        if (it == boxes_.end() || m.template_id < 0 || m.template_id >= (int)it->second.size()) continue;
        const Rect& bb = it->second[m.template_id];
        if (m.x < 0 || m.y < 0 || m.x + bb.width > image.cols + padMultiple_ || m.y + bb.height > image.rows + padMultiple_) continue;
        int classIndex = (int)(std::find(ids.begin(), ids.end(), m.class_id) - ids.begin());
        float* r = out.ptr<float>(n++);
        r[0] = (float)m.x; r[1] = (float)m.y; r[2] = m.similarity;
        r[3] = (float)m.template_id; r[4] = (float)classIndex;
    }
    return n ? out.rowRange(0, n).clone() : Mat();
}

Mat LinemodJS::getTemplateInfo(const String& classId, int templateId) const
{
    std::map<String, std::vector<Rect> >::const_iterator it = boxes_.find(classId);
    if (it == boxes_.end() || templateId < 0 || templateId >= (int)it->second.size()) return Mat();
    const std::vector<linemod::Template>& t = detector_->getTemplates(classId, templateId);
    const Rect& bb = it->second[templateId];
    Mat out(1, 6, CV_32F);
    float* r = out.ptr<float>();
    r[0] = (float)bb.x; r[1] = (float)bb.y; r[2] = (float)bb.width; r[3] = (float)bb.height;
    r[4] = t.empty() ? 0.f : (float)t[0].features.size();
    r[5] = (float)detector_->pyramidLevels();
    return out;
}

Mat LinemodJS::getTemplateFeatures(const String& classId, int templateId) const
{
    std::map<String, std::vector<Rect> >::const_iterator it = boxes_.find(classId);
    if (it == boxes_.end() || templateId < 0 || templateId >= (int)it->second.size()) return Mat();
    const std::vector<linemod::Template>& t = detector_->getTemplates(classId, templateId);
    if (t.empty() || t[0].features.empty()) return Mat();
    Mat out((int)t[0].features.size(), 3, CV_32S);
    for (int i = 0; i < out.rows; ++i)
    {
        int* r = out.ptr<int>(i);
        r[0] = t[0].features[i].x; r[1] = t[0].features[i].y; r[2] = t[0].features[i].label;
    }
    return out;
}

Mat LinemodJS::quantize(const Mat& image) const
{
    Mat bgr, img, q, color;
    if (!toBGR(image, bgr)) return Mat();
    pad(bgr, img, BORDER_REPLICATE);
    Ptr<linemod::QuantizedPyramid> qp = detector_->getModalities()[0]->process(img, Mat());
    qp->quantize(q);
    linemod::colormap(q, color);
    return color(Rect(0, 0, image.cols, image.rows)).clone();
}

int LinemodJS::numTemplates() const { return detector_->numTemplates(); }

int LinemodJS::numTemplatesOf(const String& classId) const
{
    return boxes_.count(classId) ? detector_->numTemplates(classId) : 0;
}

int LinemodJS::numClasses() const { return detector_->numClasses(); }

String LinemodJS::classIdAt(int index) const
{
    std::vector<String> ids = detector_->classIds();
    return (index >= 0 && index < (int)ids.size()) ? ids[index] : String();
}

} // namespace cv
