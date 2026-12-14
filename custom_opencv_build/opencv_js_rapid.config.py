# Classes and methods whitelist

core = {
    '': [
        'absdiff', 'add', 'addWeighted', 'bitwise_and', 'bitwise_not', 'bitwise_or', 'bitwise_xor', 'cartToPolar',
        'compare', 'convertScaleAbs', 'copyMakeBorder', 'countNonZero', 'determinant', 'dft', 'divide', 'eigen',
        'exp', 'flip', 'getOptimalDFTSize','gemm', 'hconcat', 'inRange', 'invert', 'kmeans', 'log', 'magnitude',
        'max', 'mean', 'meanStdDev', 'merge', 'min', 'minMaxLoc', 'mixChannels', 'multiply', 'norm', 'normalize',
        'perspectiveTransform', 'polarToCart', 'pow', 'randn', 'randu', 'reduce', 'repeat', 'rotate', 'setIdentity', 'setRNGSeed',
        'solve', 'solvePoly', 'split', 'sqrt', 'subtract', 'trace', 'transform', 'transpose', 'vconcat',
        'setLogLevel', 'getLogLevel',
        'LUT',
    ],
    'Algorithm': [],
}

imgproc = {
    '': [
        'Canny',
        'GaussianBlur',
        'Laplacian',
        'HoughLines',
        'HoughLinesP',
        'HoughCircles',
        'Scharr',
        'Sobel',
        'adaptiveThreshold',
        'approxPolyDP',
        'arcLength',
        'bilateralFilter',
        'blur',
        'boundingRect',
        'boxFilter',
        'calcBackProject',
        'calcHist',
        'circle',
        'compareHist',
        'connectedComponents',
        'connectedComponentsWithStats',
        'contourArea',
        'convexHull',
        'convexityDefects',
        'cornerHarris',
        'cornerMinEigenVal',
        'createCLAHE',
        'createLineSegmentDetector',
        'cvtColor',
        'demosaicing',
        'dilate',
        'distanceTransform',
        'distanceTransformWithLabels',
        'drawContours',
        'ellipse',
        'ellipse2Poly',
        'equalizeHist',
        'erode',
        'filter2D',
        'findContours',
        'fitEllipse',
        'fitLine',
        'floodFill',
        'getAffineTransform',
        'getPerspectiveTransform',
        'getRotationMatrix2D',
        'getStructuringElement',
        'goodFeaturesToTrack',
        'cornerSubPix',  # added: sub-pixel chessboard corners for camera calibration
        'grabCut',
        #'initUndistortRectifyMap',  # 4.x: moved to calib3d
        'integral',
        'integral2',
        'isContourConvex',
        'line',
        'matchShapes',
        'matchTemplate',
        'medianBlur',
        'minAreaRect',
        'minEnclosingCircle',
        'moments',
        'morphologyEx',
        'pointPolygonTest',
        'putText',
        'pyrDown',
        'pyrUp',
        'rectangle',
        'remap',
        'resize',
        'sepFilter2D',
        'threshold',
        #'undistort',  # 4.x: moved to calib3d
        'warpAffine',
        'warpPerspective',
        'warpPolar',
        'watershed',
        'fillPoly',
        'fillConvexPoly',
        'polylines',
    ],
    'CLAHE': ['apply', 'collectGarbage', 'getClipLimit', 'getTilesGridSize', 'setClipLimit', 'setTilesGridSize'],
    'segmentation_IntelligentScissorsMB': [
        'IntelligentScissorsMB',
        'setWeights',
        'setGradientMagnitudeMaxLimit',
        'setEdgeFeatureZeroCrossingParameters',
        'setEdgeFeatureCannyParameters',
        'applyImage',
        'applyImageFeatures',
        'buildMap',
        'getContour'
    ],
}

objdetect = {'': ['groupRectangles', 'getPredefinedDictionary', 'extendDictionary',
                  'drawDetectedMarkers', 'generateImageMarker', 'drawDetectedCornersCharuco',
                  'drawDetectedDiamonds'],
             'HOGDescriptor': ['load', 'HOGDescriptor', 'getDefaultPeopleDetector', 'getDaimlerPeopleDetector', 'setSVMDetector', 'detectMultiScale'],
             'CascadeClassifier': ['load', 'detectMultiScale2', 'CascadeClassifier', 'detectMultiScale3', 'empty', 'detectMultiScale'],
             'GraphicalCodeDetector': ['decode', 'detect', 'detectAndDecode', 'detectMulti', 'decodeMulti', 'detectAndDecodeMulti'],
             'QRCodeDetector': ['QRCodeDetector', 'decode', 'detect', 'detectAndDecode', 'detectMulti', 'decodeMulti', 'detectAndDecodeMulti', 'decodeCurved', 'detectAndDecodeCurved', 'setEpsX', 'setEpsY'],
             'aruco_PredefinedDictionaryType': [],
             'aruco_Dictionary': ['Dictionary', 'getDistanceToId', 'generateImageMarker', 'getByteListFromBits', 'getBitsFromByteList'],
             'aruco_Board': ['Board', 'matchImagePoints', 'generateImage'],
             'aruco_GridBoard': ['GridBoard', 'generateImage', 'getGridSize', 'getMarkerLength', 'getMarkerSeparation', 'matchImagePoints'],
             'aruco_CharucoParameters': ['CharucoParameters'],
             'aruco_CharucoBoard': ['CharucoBoard', 'generateImage', 'getChessboardCorners', 'getNearestMarkerCorners', 'checkCharucoCornersCollinear', 'matchImagePoints', 'getLegacyPattern', 'setLegacyPattern'],
             'aruco_DetectorParameters': ['DetectorParameters'],
             'aruco_RefineParameters': ['RefineParameters'],
             'aruco_ArucoDetector': ['ArucoDetector', 'detectMarkers', 'refineDetectedMarkers', 'setDictionary', 'setDetectorParameters', 'setRefineParameters'],
             'aruco_CharucoDetector': ['CharucoDetector', 'setBoard', 'setCharucoParameters', 'setDetectorParameters', 'setRefineParameters', 'detectBoard', 'detectDiamonds'],
             'QRCodeDetectorAruco_Params': ['Params'],
             'QRCodeDetectorAruco': ['QRCodeDetectorAruco', 'decode', 'detect', 'detectAndDecode', 'detectMulti', 'decodeMulti', 'detectAndDecodeMulti', 'setDetectorParameters', 'setArucoParameters'],
             'barcode_BarcodeDetector': ['BarcodeDetector', 'decode', 'detect', 'detectAndDecode', 'detectMulti', 'decodeMulti', 'detectAndDecodeMulti', 'decodeWithType', 'detectAndDecodeWithType'],
             'FaceDetectorYN': ['setInputSize', 'getInputSize', 'setScoreThreshold', 'getScoreThreshold', 'setNMSThreshold', 'getNMSThreshold',
                                'setTopK', 'getTopK', 'detect', 'create'],
}

video = {
    '': [
        'CamShift',
        'calcOpticalFlowFarneback',
        'calcOpticalFlowPyrLK',
        'createBackgroundSubtractorMOG2',
        'findTransformECC',
        'meanShift',
    ],
    'BackgroundSubtractorMOG2': ['BackgroundSubtractorMOG2', 'apply'],
    'BackgroundSubtractor': ['apply', 'getBackgroundImage'],
    # issue #21070: 'Tracker': ['init', 'update'],
    'TrackerMIL': ['create'],
    'TrackerMIL_Params': [],
}

dnn = {'dnn_Net': ['setInput', 'forward', 'setPreferableBackend','getUnconnectedOutLayersNames'],
       '': ['readNetFromCaffe', 'readNetFromTensorflow', 'readNetFromTorch', 'readNetFromDarknet',
            'readNetFromONNX', 'readNetFromTFLite', 'readNet', 'blobFromImage']}

features2d = {'Feature2D': ['detect', 'compute', 'detectAndCompute', 'descriptorSize', 'descriptorType', 'defaultNorm', 'empty', 'getDefaultName'],
              'BRISK': ['create', 'getDefaultName'],
              'ORB': ['create', 'setMaxFeatures', 'setScaleFactor', 'setNLevels', 'setEdgeThreshold', 'setFastThreshold', 'setFirstLevel', 'setWTA_K', 'setScoreType', 'setPatchSize', 'getFastThreshold', 'getDefaultName'],
              'MSER': ['create', 'detectRegions', 'setDelta', 'getDelta', 'setMinArea', 'getMinArea', 'setMaxArea', 'getMaxArea', 'setPass2Only', 'getPass2Only', 'getDefaultName'],
              'FastFeatureDetector': ['create', 'setThreshold', 'getThreshold', 'setNonmaxSuppression', 'getNonmaxSuppression', 'setType', 'getType', 'getDefaultName'],
              'AgastFeatureDetector': ['create', 'setThreshold', 'getThreshold', 'setNonmaxSuppression', 'getNonmaxSuppression', 'setType', 'getType', 'getDefaultName'],
              'GFTTDetector': ['create', 'setMaxFeatures', 'getMaxFeatures', 'setQualityLevel', 'getQualityLevel', 'setMinDistance', 'getMinDistance', 'setBlockSize', 'getBlockSize', 'setHarrisDetector', 'getHarrisDetector', 'setK', 'getK', 'getDefaultName'],
              'SimpleBlobDetector': ['create', 'setParams', 'getParams', 'getDefaultName'],
              'SimpleBlobDetector_Params': [],
              'KAZE': ['create', 'setExtended', 'getExtended', 'setUpright', 'getUpright', 'setThreshold', 'getThreshold', 'setNOctaves', 'getNOctaves', 'setNOctaveLayers', 'getNOctaveLayers', 'setDiffusivity', 'getDiffusivity', 'getDefaultName'],
              'AKAZE': ['create', 'setDescriptorType', 'getDescriptorType', 'setDescriptorSize', 'getDescriptorSize', 'setDescriptorChannels', 'getDescriptorChannels', 'setThreshold', 'getThreshold', 'setNOctaves', 'getNOctaves', 'setNOctaveLayers', 'getNOctaveLayers', 'setDiffusivity', 'getDiffusivity', 'getDefaultName'],
              'DescriptorMatcher': ['add', 'clear', 'empty', 'isMaskSupported', 'train', 'match', 'knnMatch', 'radiusMatch', 'clone', 'create'],
              'BFMatcher': ['isMaskSupported', 'create'],
              '': ['drawKeypoints', 'drawMatches', 'drawMatchesKnn']}

photo = {'': ['createAlignMTB', 'createCalibrateDebevec', 'createCalibrateRobertson', \
              'createMergeDebevec', 'createMergeMertens', 'createMergeRobertson', \
              'createTonemapDrago', 'createTonemapMantiuk', 'createTonemapReinhard', 'inpaint'],
        'CalibrateCRF': ['process'],
        'AlignMTB' : ['calculateShift', 'shiftMat', 'computeBitmaps', 'getMaxBits', 'setMaxBits', \
                      'getExcludeRange', 'setExcludeRange', 'getCut', 'setCut'],
        'CalibrateDebevec' : ['getLambda', 'setLambda', 'getSamples', 'setSamples', 'getRandom', 'setRandom'],
        'CalibrateRobertson' : ['getMaxIter', 'setMaxIter', 'getThreshold', 'setThreshold', 'getRadiance'],
        'MergeExposures' : ['process'],
        'MergeDebevec' : ['process'],
        'MergeMertens' : ['process', 'getContrastWeight', 'setContrastWeight', 'getSaturationWeight', \
                          'setSaturationWeight', 'getExposureWeight', 'setExposureWeight'],
        'MergeRobertson' : ['process'],
        'Tonemap' : ['process' , 'getGamma', 'setGamma'],
        'TonemapDrago' : ['getSaturation', 'setSaturation', 'getBias', 'setBias', \
                          'getSigmaColor', 'setSigmaColor', 'getSigmaSpace','setSigmaSpace'],
        'TonemapMantiuk' : ['getScale', 'setScale', 'getSaturation', 'setSaturation'],
        'TonemapReinhard' : ['getIntensity', 'setIntensity', 'getLightAdaptation', 'setLightAdaptation', \
                             'getColorAdaptation', 'setColorAdaptation']
        }

calib3d = {
    '': [
        'findHomography',
        'calibrateCameraExtended',
        'drawFrameAxes',
        'estimateAffine2D',
        'getDefaultNewCameraMatrix',
        'initUndistortRectifyMap',
        'Rodrigues',
        'solvePnP',
        'solvePnPRansac',
        'solvePnPRefineLM',
        'projectPoints',
        'undistort',

        # cv::fisheye namespace
        'fisheye_initUndistortRectifyMap',
        'fisheye_projectPoints',

        # Added for OpenCV-Examples-in-JavaScript: two-view geometry for the structure-from-motion demo
        'findEssentialMat',
        'findFundamentalMat',
        'recoverPose',
        'decomposeEssentialMat',
        'triangulatePoints',
        'computeCorrespondEpilines',

        # Added for OpenCV-Examples-in-JavaScript: camera calibration
        'calibrateCamera',
        'findChessboardCorners',
        'findChessboardCornersSB',
        'drawChessboardCorners',
        'getOptimalNewCameraMatrix',

        # Added for OpenCV-Examples-in-JavaScript: dense stereo for the structure-from-motion pages
        'stereoRectify',
        'stereoRectifyUncalibrated',
        'reprojectImageTo3D',
        'validateDisparity',
        'filterSpeckles',
    ],
    'StereoMatcher': ['compute', 'getMinDisparity', 'setMinDisparity', 'getNumDisparities', 'setNumDisparities',
                      'getBlockSize', 'setBlockSize', 'getSpeckleWindowSize', 'setSpeckleWindowSize',
                      'getSpeckleRange', 'setSpeckleRange', 'getDisp12MaxDiff', 'setDisp12MaxDiff'],
    'StereoBM': ['create', 'getPreFilterType', 'setPreFilterType', 'getPreFilterSize', 'setPreFilterSize',
                 'getPreFilterCap', 'setPreFilterCap', 'getTextureThreshold', 'setTextureThreshold',
                 'getUniquenessRatio', 'setUniquenessRatio', 'getSmallerBlockSize', 'setSmallerBlockSize'],
    'StereoSGBM': ['create', 'getPreFilterCap', 'setPreFilterCap', 'getUniquenessRatio', 'setUniquenessRatio',
                   'getP1', 'setP1', 'getP2', 'setP2', 'getMode', 'setMode'],
}

# --- Added for OpenCV-Examples-in-JavaScript: contrib "rapid" (silhouette-based 3D object tracking) ---
rapid = {
    '': ['rapid_drawWireframe', 'rapid_drawSearchLines', 'rapid_drawCorrespondencies',
         'rapid_extractControlPoints', 'rapid_extractLineBundle', 'rapid_findCorrespondencies',
         'rapid_convertCorrespondencies'],
    'rapid_Tracker': ['compute', 'clearState'],
    'rapid_Rapid': ['create'],
    'rapid_OLSTracker': ['create'],
    'rapid_GOSTracker': ['create'],
}

# --- Added for OpenCV-Examples-in-JavaScript: contrib "rgbd" ---
# LINEMOD via the cv::LinemodJS wrapper (linemod_js/), plus the depth-processing API of cv::rgbd, bound directly
# (exposed with an rgbd_ prefix). Deliberately NOT exported, for patent reasons:
#  - KinectFusion / ColoredKinFu / LargeKinFu / DynaFu (patented; OPENCV_ENABLE_NONFREE=OFF, so not even compiled),
#  - ICPOdometry, RgbdICPOdometry, FastICPOdometry: ICP registration of consecutive depth frames is claimed by
#    US8401242B2 "Real-time camera tracking using depth maps" (active until 2031). Only the photometric
#    RgbdOdometry (Steinbruecker et al. 2011) is exported.
# Also not exported: OdometryFrame / RgbdFrame and Odometry.compute2 / prepareFrameCache (Ptr<OdometryFrame>& arguments).
_rgbd_odometry_common = ['create', 'compute', 'getCameraMatrix', 'setCameraMatrix', 'getTransformType', 'setTransformType',
                         'getIterationCounts', 'setIterationCounts']
_rgbd_odometry_limits = ['getMinDepth', 'setMinDepth', 'getMaxDepth', 'setMaxDepth', 'getMaxDepthDiff', 'setMaxDepthDiff',
                         'getMaxPointsPart', 'setMaxPointsPart', 'getMaxTranslation', 'setMaxTranslation',
                         'getMaxRotation', 'setMaxRotation']
rgbd = {
    'LinemodJS': ['LinemodJS', 'addTemplate', 'match', 'getTemplateInfo', 'getTemplateFeatures', 'quantize',
                  'numTemplates', 'numTemplatesOf', 'numClasses', 'classIdAt', 'paddingMultiple', 'clear'],
    '': ['rgbd_depthTo3d', 'rgbd_depthTo3dSparse', 'rgbd_rescaleDepth', 'rgbd_registerDepth', 'rgbd_warpFrame'],
    'rgbd_RgbdNormals': ['create', 'apply', 'initialize', 'getRows', 'setRows', 'getCols', 'setCols',
                         'getWindowSize', 'setWindowSize', 'getDepth', 'setDepth', 'getK', 'setK', 'getMethod', 'setMethod'],
    'rgbd_DepthCleaner': ['create', 'apply', 'initialize', 'getWindowSize', 'setWindowSize', 'getDepth', 'setDepth',
                          'getMethod', 'setMethod'],
    'rgbd_RgbdPlane': ['create', 'apply', 'getBlockSize', 'setBlockSize', 'getMinSize', 'setMinSize', 'getMethod', 'setMethod',
                       'getThreshold', 'setThreshold', 'getSensorErrorA', 'setSensorErrorA', 'getSensorErrorB',
                       'setSensorErrorB', 'getSensorErrorC', 'setSensorErrorC'],
    'rgbd_Odometry': ['compute'],
    'rgbd_RgbdOdometry': _rgbd_odometry_common + _rgbd_odometry_limits + ['getMinGradientMagnitudes', 'setMinGradientMagnitudes'],
}

# --- Added for OpenCV-Examples-in-JavaScript: contrib "dpm" via the cv::DPMJS wrapper (dpm_js/) ---
dpm = {
    'DPMJS': ['DPMJS', 'addModel', 'build', 'detect', 'minImageSize', 'numModels', 'classNameAt', 'clear'],
}

white_list = makeWhiteList([core, imgproc, objdetect, video, dnn, features2d, photo, calib3d, rapid, rgbd, dpm])

# namespace_prefix_override['dnn'] = ''  # compatibility stuff (enabled by default)
# namespace_prefix_override['aruco'] = ''  # compatibility stuff (enabled by default)
