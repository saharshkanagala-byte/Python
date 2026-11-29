import cv2
import mediapipe as mp
import sys
import pyautogui
pyautogui.PAUSE = 0
face_mesh = mp.solutions.face_mesh.FaceMesh(refine_landmarks=True)
cam = cv2.VideoCapture(0)
WINDOW = 'Virtual Mouse'
screen_w, screen_h = pyautogui.size()
SENS = 7
center_x, center_y = None, None
SMOOTH = 1           
cur_x, cur_y = screen_w / 2, screen_h / 2
while True:
  ok, frame = cam.read()
  frame = cv2.flip(frame,1)
  frame_h, frame_w, _ = frame.shape
  if not ok:
    break

  rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
  output = face_mesh.process(rgb_frame)
  landmark_points = output.multi_face_landmarks
  landmarks = landmark_points[0].landmark
  if landmark_points:

    for landmark in landmarks:
      x = int(landmark.x * frame_w)
      y = int(landmark.y * frame_h)
      cv2.circle(frame, (x,y), 3, (0,255,0))
      if id == 1:
        landmarks = landmark_points[0].landmark
        if center_x is None:
          center_x, center_y = landmark.x, landmark.y   # first detected position = center
        screen_x = screen_w * ((landmark.x - center_x) * SENS + 0.5)
        screen_y = screen_h * ((landmark.y - center_y) * SENS + 0.5)
        screen_x = min(max(screen_x, 5), screen_w - 5)
        screen_y = min(max(screen_y, 5), screen_h - 5)
        dx = screen_x - cur_x
        dy = screen_y - cur_y
        if abs(dx) > 8 or abs(dy) > 8:     
          cur_x += dx * SMOOTH
          cur_y += dy * SMOOTH
        pyautogui.moveTo(cur_x, cur_y)
      left = [landmarks[374], landmarks[386]]
    for landmark in left:
      x = int(landmark.x * frame_w)
      y = int(landmark.y * frame_h)
      cv2.circle(frame, (x,y), 3, (0,255,255))
    if (left[0].y  - left[1].y) < 0.004:
        pyautogui.click()
        pyautogui.sleep(1)

    print(x,y)
  cv2.imshow(WINDOW, frame)
 # cv2.waitKey(1)
  key = cv2.waitKey(1) & 0xFF
  if key == ord('q') or cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) < 1:
        cam.release()
        cv2.destroyAllWindows()
        sys.exit()