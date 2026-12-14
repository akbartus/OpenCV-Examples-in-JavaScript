// DPMJS: JavaScript-friendly wrapper around cv::dpm::DPMDetector (see dpm_js.hpp). Apache-2.0.
#include "precomp.hpp"
#include "opencv2/dpm/dpm_js.hpp"
#include "opencv2/imgproc.hpp"

#include <cctype>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
#include <sys/stat.h>

namespace cv {

static const char* kDir = "/dpm_js";

// Reads the number between <tag> and </tag> (first occurrence). Returns false if missing.
static bool readNumber(const std::string& s, const char* tag, double& value)
{
    std::string open = std::string("<") + tag + ">";
    size_t p = s.find(open);
    if (p == std::string::npos) return false;
    p += open.size();
    char* end = 0;
    value = std::strtod(s.c_str() + p, &end);
    return end != s.c_str() + p;
}

DPMJS::DPMJS() : dirty_(false) {}

bool DPMJS::addModel(const String& className, const String& xmlText)
{
    if (className.empty()) return false;
    const std::string& s = xmlText;
    if (s.find("<opencv_storage>") == std::string::npos || s.find("</opencv_storage>") == std::string::npos)
        return false;
    // The nodes CascadeModel::deserialize() reads (dpm_model.cpp); some carry attributes (<PCAcoeff type_id=...>).
    static const char* required[] = { "SBin", "Interval", "MaxSizeX", "MaxSizeY", "NumComponents",
                                      "NumFeatures", "PCADim", "ScoreThreshold", "PCAcoeff",
                                      "Bias", "RootFilters", "RootPCAFilters", "PartFilters",
                                      "PartPCAFilters", "PrunThreshold", "Anchor", "Deformation",
                                      "NumParts", "PartOrder", "LocationWeight" };
    for (size_t i = 0; i < sizeof(required) / sizeof(required[0]); i++)
    {
        std::string tag = std::string("<") + required[i];
        bool found = false;
        for (size_t p = s.find(tag); p != std::string::npos && !found; p = s.find(tag, p + 1))
        {
            char c = p + tag.size() < s.size() ? s[p + tag.size()] : 0;
            found = (c == '>' || c == ' ' || c == '\t' || c == '\n' || c == '\r');
        }
        if (!found) return false;
    }

    double sbin = 0, interval = 0;
    if (!readNumber(s, "SBin", sbin) || !readNumber(s, "Interval", interval) || sbin < 1 || interval < 1)
        return false;
    // dpm_feature.cpp: maxScale = 1 + floor(log(min(w,h) / (5 * sbin)) / log(2^(1/interval))) must be >= interval,
    // i.e. min(w,h) >= 5 * sbin * 2^((interval - 1) / interval). Add 1 px for rounding.
    int minSize = (int)std::ceil(5.0 * sbin * std::pow(2.0, (interval - 1.0) / interval)) + 1;

    mkdir(kDir, 0777);  // EEXIST is fine
    // File name: index + sanitized class name (DPMDetector also requires the ".xml" suffix).
    std::string safe;
    for (size_t i = 0; i < className.size() && i < 40; i++)
    {
        char c = className[i];
        safe += (std::isalnum((unsigned char)c) || c == '_' || c == '-') ? c : '_';
    }
    std::string path = format("%s/%d_%s.xml", kDir, (int)files_.size(), safe.c_str());
    FILE* f = std::fopen(path.c_str(), "wb");
    if (!f) return false;
    size_t n = std::fwrite(s.data(), 1, s.size(), f);
    std::fclose(f);
    if (n != s.size()) { std::remove(path.c_str()); return false; }

    files_.push_back(path);
    names_.push_back(className);
    minSizes_.push_back(minSize);
    dirty_ = true;
    return true;
}

bool DPMJS::build()
{
    if (files_.empty()) { detector_.release(); dirty_ = false; return false; }
    detector_ = dpm::DPMDetector::create(files_, names_);
    dirty_ = false;
    return detector_ && !detector_->isEmpty();
}

int DPMJS::minImageSize() const
{
    int m = 0;
    for (size_t i = 0; i < minSizes_.size(); i++) m = std::max(m, minSizes_[i]);
    return m;
}

Mat DPMJS::detect(const Mat& image)
{
    if (image.empty() || image.dims != 2 || image.depth() != CV_8U) return Mat();
    if (files_.empty()) return Mat();
    if (std::min(image.cols, image.rows) < minImageSize()) return Mat();
    if (dirty_ || !detector_) { if (!build()) return Mat(); }

    // DPMCascade::detect() converts its argument in place (to CV_64FC3), so always pass a private 3-channel copy.
    Mat bgr;
    switch (image.channels())
    {
    case 1: cvtColor(image, bgr, COLOR_GRAY2BGR); break;
    case 3: image.copyTo(bgr); break;
    case 4: cvtColor(image, bgr, COLOR_RGBA2BGR); break;
    default: return Mat();
    }

    std::vector<dpm::DPMDetector::ObjectDetection> ds;
    detector_->detect(bgr, ds);
    std::stable_sort(ds.begin(), ds.end(),
        [](const dpm::DPMDetector::ObjectDetection& a, const dpm::DPMDetector::ObjectDetection& b) { return a.score > b.score; });
    if (ds.empty()) return Mat();
    Mat out((int)ds.size(), 6, CV_32F);
    for (int i = 0; i < (int)ds.size(); i++)
    {
        float* r = out.ptr<float>(i);
        r[0] = (float)ds[i].rect.x; r[1] = (float)ds[i].rect.y;
        r[2] = (float)ds[i].rect.width; r[3] = (float)ds[i].rect.height;
        r[4] = ds[i].score; r[5] = (float)ds[i].classID;
    }
    return out;
}

int DPMJS::numModels() const { return (int)names_.size(); }

String DPMJS::classNameAt(int index) const
{
    if (index < 0 || index >= (int)names_.size()) return String();
    return names_[index];
}

void DPMJS::clear()
{
    for (size_t i = 0; i < files_.size(); i++) std::remove(files_[i].c_str());
    files_.clear(); names_.clear(); minSizes_.clear();
    detector_.release();
    dirty_ = false;
}

} // namespace cv
