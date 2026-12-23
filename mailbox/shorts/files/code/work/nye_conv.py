import cv2, glob, os, time
while not os.path.exists('nye_STOPCONV'):
    fs = sorted(glob.glob('nye_frames/f_*.png'))
    for f in fs[:-2]:
        im = cv2.imread(f)
        if im is None: continue
        cv2.imwrite(f[:-4] + '.jpg', im, [cv2.IMWRITE_JPEG_QUALITY, 96]); os.remove(f)
    time.sleep(8)
