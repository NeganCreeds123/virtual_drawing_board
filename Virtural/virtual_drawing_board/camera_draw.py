import cv2
import numpy as np
import mediapipe as mp
import time
import math
from datetime import datetime

mp_hands = mp.solutions.hands
mp_drawing = mp.solutions.drawing_utils

# Settings
FRAME_WIDTH = 1280
FRAME_HEIGHT = 720
BRUSH_SIZE = 5
DRAW_COLOR = (0, 0, 0)  # BGR
ERASER_COLOR = (255, 255, 255)
PINCH_THRESHOLD = 40  # pixels
ERASER_THRESHOLD = 40  # pixels (index+middle close -> erase)


def distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def main():
    print('Starting camera_draw.py')
    try:
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    except Exception as e:
        print('VideoCapture exception:', e)
        return
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)

    canvas = np.ones((FRAME_HEIGHT, FRAME_WIDTH, 3), dtype=np.uint8) * 255
    strokes = []  # list of strokes; each stroke is dict with 'points', 'color', 'thickness'
    current_stroke = None
    color = DRAW_COLOR
    thickness = BRUSH_SIZE
    eraser = False

    prev_point = None

    try:
        with mp_hands.Hands(min_detection_confidence=0.6, min_tracking_confidence=0.6, max_num_hands=1) as hands:
            last_time = time.time()
            while True:
                # initialize per-frame flags so they always exist
                drawing = False
                erase_gesture = False
                ret, frame = cap.read()
                if not ret:
                    break
                frame = cv2.flip(frame, 1)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                results = hands.process(frame_rgb)

                index_point = None
                thumb_point = None
                if results.multi_hand_landmarks:
                    hand_landmarks = results.multi_hand_landmarks[0]
                    h, w, _ = frame.shape
                    # landmark 8 = index finger tip, 4 = thumb tip
                    ix = int(hand_landmarks.landmark[8].x * w)
                    iy = int(hand_landmarks.landmark[8].y * h)
                    tx = int(hand_landmarks.landmark[4].x * w)
                    ty = int(hand_landmarks.landmark[4].y * h)
                    # middle fingertip landmark 12
                    mx = int(hand_landmarks.landmark[12].x * w)
                    my = int(hand_landmarks.landmark[12].y * h)
                    index_point = (ix, iy)
                    thumb_point = (tx, ty)
                    middle_point = (mx, my)
                    mp_drawing.draw_landmarks(frame, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    # Determine pinch (draw) state by thumb-index distance
                    drawing = False
                    erase_gesture = False
                    if index_point and thumb_point:
                        d = distance(index_point, thumb_point)
                        if d < PINCH_THRESHOLD:
                            drawing = True
                    # Two-finger (index+middle) close -> temporary eraser
                    if index_point and 'middle_point' in locals():
                        if distance(index_point, middle_point) < ERASER_THRESHOLD:
                            erase_gesture = True

                # Manage strokes
                if drawing:
                    if current_stroke is None:
                        # effective eraser if keyboard toggle OR finger gesture
                        effective_eraser = eraser or erase_gesture
                        current_stroke = {'points': [], 'color': ERASER_COLOR if effective_eraser else color, 'thickness': thickness}
                        strokes.append(current_stroke)
                    # add point
                    if index_point:
                        current_stroke['points'].append(index_point)
                        if prev_point is None:
                            prev_point = index_point
                        # draw line segment on canvas
                        cv2.line(canvas, prev_point, index_point, current_stroke['color'], current_stroke['thickness'], lineType=cv2.LINE_AA)
                        prev_point = index_point
                else:
                    # release
                    current_stroke = None
                    prev_point = None

                # Composite display
                overlay = cv2.addWeighted(frame, 0.5, canvas, 0.5, 0)

                # HUD text
                fps = 1.0 / (time.time() - last_time) if time.time() != last_time else 0.0
                last_time = time.time()
                # HUD mode text: show if eraser active (keyboard or gesture)
                effective_eraser = eraser or erase_gesture
                mode_text = 'Eraser (gesture)' if effective_eraser and erase_gesture else ('Eraser' if effective_eraser else 'Draw')
                cv2.putText(overlay, f'Mode: {mode_text} - Color: {current_stroke["color"] if current_stroke else color}', (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,0), 2)
                cv2.putText(overlay, f'Brush: {thickness}  FPS: {int(fps)}', (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0,0,0), 2)
                cv2.putText(overlay, "Keys: c=clear  u=undo  s=save  e=toggle eraser  [/] change size  1-4 colors  q=quit", (10, FRAME_HEIGHT-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (50,50,50), 1)

                cv2.imshow('Virtual Drawing - Camera', overlay)

                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
                elif key == ord('c'):
                    canvas[:] = 255
                    strokes.clear()
                elif key == ord('s'):
                    fname = f'draw_{datetime.now().strftime("%Y%m%d_%H%M%S")}.png'
                    cv2.imwrite(fname, canvas)
                    print('Saved', fname)
                elif key == ord('e'):
                    eraser = not eraser
                elif key == ord('u'):
                    # undo last stroke
                    if strokes:
                        strokes.pop()
                        # redraw canvas from strokes
                        canvas[:] = 255
                        for st in strokes:
                            pts = st['points']
                            for i in range(1, len(pts)):
                                cv2.line(canvas, pts[i-1], pts[i], st['color'], st['thickness'], lineType=cv2.LINE_AA)
                elif key == ord('['):
                    thickness = max(1, thickness - 1)
                elif key == ord(']'):
                    thickness += 1
                elif key == ord('1'):
                    color = (0, 0, 0)
                    eraser = False
                elif key == ord('2'):
                    color = (0, 0, 255)  # red
                    eraser = False
                elif key == ord('3'):
                    color = (0, 255, 0)  # green
                    eraser = False
                elif key == ord('4'):
                    color = (255, 0, 0)  # blue
                    eraser = False

    except Exception as e:
        print('Runtime exception in main loop:', e)
    finally:
        cap.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
