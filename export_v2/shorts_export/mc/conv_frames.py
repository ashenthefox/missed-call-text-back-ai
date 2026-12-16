"""PNG->JPG converter that runs next to the renderer to save disk.  usage: python3 conv_frames.py <frames_dir>
Stops when a file named STOPCONV exists in the current directory. Leaves the 2 newest PNGs (still being written)."""
import cv2, glob, os, sys, time
d = sys.argv[1]
while not os.path.exists('STOPCONV'):
    for f in sorted(glob.glob(f'{d}/f_*.png'))[:-2]:
        im = cv2.imread(f)
        if im is None: continue
        cv2.imwrite(f[:-4] + '.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 96]); os.remove(f)
    time.sleep(8)
for f in glob.glob(f'{d}/f_*.png'):
    im = cv2.imread(f)
    if im is not None: cv2.imwrite(f[:-4] + '.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 96]); os.remove(f)
