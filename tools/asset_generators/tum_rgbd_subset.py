"""Builds rgbd_processing/ (a small subset of the TUM RGB-D benchmark).

Source: TUM RGB-D benchmark, sequence freiburg3_long_office_household (CC BY 4.0),
https://cvg.cit.tum.de/data/datasets/rgbd-dataset  (download and extract the .tgz first).

Usage:  python3 tum_rgbd_subset.py <extracted_sequence_dir> <output_dir>
            [--start 1.0] [--pairs 100] [--step 2] [--half]

* RGB/depth association as in TUM's associate.py (own implementation): all candidate
  pairs with |t_rgb - t_depth| < 0.02 s, chosen greedily by smallest difference,
  each image used at most once, sorted by RGB time.
* Ground-truth pose for each pair: nearest groundtruth.txt line to the RGB timestamp
  (must be within 0.02 s; ground truth is 100 Hz so it is within ~0.005 s).
* --half: RGB resized 640x480 -> 320x240 with area interpolation; depth takes the
  top-left sample of each 2x2 block (no mixing of depths across edges, 0 = missing
  stays 0). Intrinsics: fx/2, fy/2, cx/2, cy/2 (depth sampling convention; the RGB area
  filter is offset by 0.25 px from this, which is negligible).
Requires numpy, pillow.
"""
import argparse, json, os
import numpy as np
from PIL import Image

FR3 = dict(fx=535.4, fy=539.2, cx=320.1, cy=247.6, width=640, height=480)  # TUM file_formats page, fr3 (already undistorted)


def read_list(path):
    out = []
    for line in open(path):
        if line.startswith('#') or not line.strip():
            continue
        p = line.split()
        out.append((float(p[0]), p[1:]))
    return out


def associate(a, b, max_diff=0.02):
    cand = sorted((abs(ta - tb), ta, tb) for ta, _ in a for tb, _ in b if abs(ta - tb) < max_diff)
    used_a, used_b, pairs = set(), set(), []
    for d, ta, tb in cand:
        if ta in used_a or tb in used_b:
            continue
        used_a.add(ta); used_b.add(tb); pairs.append((ta, tb))
    return sorted(pairs)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('seq'); ap.add_argument('out')
    ap.add_argument('--start', type=float, default=1.0, help='seconds after the first RGB frame')
    ap.add_argument('--pairs', type=int, default=100)
    ap.add_argument('--step', type=int, default=2, help='keep every n-th associated pair')
    ap.add_argument('--half', action='store_true')
    a = ap.parse_args()
    rgb = read_list(os.path.join(a.seq, 'rgb.txt'))
    dep = read_list(os.path.join(a.seq, 'depth.txt'))
    gt = np.array([[float(x) for x in l.split()] for l in open(os.path.join(a.seq, 'groundtruth.txt')) if not l.startswith('#') and l.strip()])
    t0 = rgb[0][0] + a.start
    rgb_w = [r for r in rgb if r[0] >= t0 - 0.05]
    dep_w = [d for d in dep if d[0] >= t0 - 0.05]
    # limit candidate search to a window big enough for the request
    span = a.pairs * a.step / 30.0 * 1.5 + 1.0
    rgb_w = [r for r in rgb_w if r[0] < t0 + span]
    dep_w = [d for d in dep_w if d[0] < t0 + span]
    pairs = [p for p in associate(rgb_w, dep_w) if p[0] >= t0][::a.step][:a.pairs]
    rgb_name = dict((t, f[0]) for t, f in rgb); dep_name = dict((t, f[0]) for t, f in dep)
    os.makedirs(os.path.join(a.out, 'rgb'), exist_ok=True)
    os.makedirs(os.path.join(a.out, 'depth'), exist_ok=True)
    s = 0.5 if a.half else 1.0
    K = dict(fx=FR3['fx'] * s, fy=FR3['fy'] * s, cx=FR3['cx'] * s, cy=FR3['cy'] * s,
             width=int(FR3['width'] * s), height=int(FR3['height'] * s))
    frames = []
    for i, (tr, td) in enumerate(pairs):
        im = Image.open(os.path.join(a.seq, rgb_name[tr])).convert('RGB')
        d = np.array(Image.open(os.path.join(a.seq, dep_name[td])))
        assert d.dtype == np.uint16 or d.dtype == np.int32, d.dtype
        d = d.astype(np.uint16)
        if a.half:
            im = im.resize((K['width'], K['height']), Image.BOX)
            d = d[0::2, 0::2]
        rn, dn = 'rgb/%03d.jpg' % i, 'depth/%03d.png' % i
        im.save(os.path.join(a.out, rn), quality=85, optimize=True)
        Image.fromarray(d).save(os.path.join(a.out, dn), optimize=True)  # 16-bit greyscale PNG
        g = gt[np.argmin(np.abs(gt[:, 0] - tr))]
        assert abs(g[0] - tr) < 0.02
        frames.append(dict(rgb=rn, depth=dn, t_rgb=round(tr, 6), t_depth=round(td, 6), t_gt=round(g[0], 4),
                           pose=dict(t=[round(v, 4) for v in g[1:4]], q_xyzw=[round(v, 4) for v in g[4:8]])))
    meta = dict(
        source='TUM RGB-D benchmark, rgbd_dataset_freiburg3_long_office_household (Sturm et al., IROS 2012), CC BY 4.0',
        url='https://cvg.cit.tum.de/data/datasets/rgbd-dataset',
        depth_scale=5000.0, depth_note='16-bit PNG, value / 5000 = metres, 0 = no measurement; registered to RGB',
        intrinsics=K,
        intrinsics_original_640x480=FR3,
        resized='640x480 -> 320x240 (RGB area filter, depth 2x2 top-left sample); intrinsics halved' if a.half else 'none',
        pose_convention='TUM groundtruth.txt: position of the colour camera optical centre (tx ty tz, metres) and '
                        'orientation (unit quaternion qx qy qz qw) in the motion-capture world frame; camera-to-world',
        association='rgb/depth nearest timestamps within 0.02 s (greedy, as TUM associate.py); pose = nearest ground-truth sample',
        frame_step='every %d-th associated pair' % a.step,
        frames=frames)
    with open(os.path.join(a.out, 'frames.json'), 'w') as f:
        json.dump(meta, f, indent=1)
    print(len(frames), 'pairs, %.2f s' % (pairs[-1][0] - pairs[0][0]))


if __name__ == '__main__':
    main()
