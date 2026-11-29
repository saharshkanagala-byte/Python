import math
import os
import random
import sys

import cv2
import mediapipe as mp
import pygame

pygame.init()
pygame.font.init()

# Folder this script lives in, so image paths work from anywhere
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMG_DIR = os.path.join(BASE_DIR, "imgs")

WIN_WIDTH = 500
WIN_HEIGHT = 800
FLOOR_Y = 730
FPS = 30

win = pygame.display.set_mode((WIN_WIDTH, WIN_HEIGHT))
pygame.display.set_caption("Flappy Bird + OpenCV")

STAT_FONT = pygame.font.SysFont("comicsans", 50)
BIG_FONT = pygame.font.SysFont("comicsans", 70)
SMALL_FONT = pygame.font.SysFont("comicsans", 30)


def load_img(name):
    """Load an image from imgs/ and make it 2x bigger."""
    img = pygame.image.load(os.path.join(IMG_DIR, name)).convert_alpha()
    return pygame.transform.scale2x(img)


BIRD_IMGS = [load_img("bird1.png"), load_img("bird2.png"), load_img("bird3.png")]
PIPE_IMG = load_img("pipe.png")
BASE_IMG = load_img("base.png")
BG_IMG = load_img("bg.png")


# =====================================================================
# Webcam (OpenCV)
# =====================================================================
PREVIEW_W, PREVIEW_H = 200, 150

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

TRACK_HAND = "Right"    # "Right", "Left", or None for either hand
# Fingertip landmark ids and a color (BGR) for each
FINGERTIPS = {4: (0, 165, 255), 8: (0, 255, 0), 12: (255, 0, 0),
              16: (255, 0, 255), 20: (0, 255, 255)}


PINCH_ON = 0.25    # ratio below this = fingers touching
PINCH_OFF = 0.45   # ratio must rise above this before the next pinch counts


def pinch_ratio(hand):
    """Thumb-tip to index-tip distance divided by hand size (wrist to middle knuckle)."""
    lm = hand.landmark
    d = lambda a, b: math.hypot(lm[a].x - lm[b].x, lm[a].y - lm[b].y)
    return d(4, 8) / (d(0, 9) + 1e-6)


class Camera:
    """Reads the webcam once per game frame and shows a small preview."""

    def __init__(self):
        self.cam = cv2.VideoCapture(0)
        self.available = self.cam.isOpened()
        self.preview = None
        self.hands = mp_hands.Hands(
            max_num_hands=2,
            model_complexity=0,
            min_detection_confidence=0.7,
            min_tracking_confidence=0.6,
        )

    def read(self):
        """Returns the latest frame (BGR, mirrored), or None if unavailable."""
        if not self.available:
            return None
        ok, frame = self.cam.read()
        if not ok:
            return None
        return cv2.flip(frame, 1)

    def track(self, frame):
        """Find the tracked hand. Returns MediaPipe's hand landmarks, or None."""
        result = self.hands.process(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
        if result.multi_hand_landmarks:
            for hand, info in zip(result.multi_hand_landmarks, result.multi_handedness):
                if TRACK_HAND is None or info.classification[0].label == TRACK_HAND:
                    return hand
        return None

    def set_preview(self, frame, hand=None):
        """Turn an OpenCV frame into a small pygame surface, with the hand points drawn on it."""
        small = cv2.resize(frame, (PREVIEW_W, PREVIEW_H))

        if hand is not None:
            # Draw on the already-resized image so the dots stay clearly visible
            mp_draw.draw_landmarks(small, hand, mp_hands.HAND_CONNECTIONS)
            for idx, color in FINGERTIPS.items():
                lm = hand.landmark[idx]
                cv2.circle(small, (int(lm.x * PREVIEW_W), int(lm.y * PREVIEW_H)), 5, color, -1)

        small = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        self.preview = pygame.image.frombuffer(small.tobytes(), (PREVIEW_W, PREVIEW_H), "RGB")

    def draw_preview(self, win):
        if self.preview is None:
            return
        x, y = WIN_WIDTH - PREVIEW_W - 10, WIN_HEIGHT - PREVIEW_H - 10
        win.blit(self.preview, (x, y))
        pygame.draw.rect(win, (255, 255, 255), (x, y, PREVIEW_W, PREVIEW_H), 3)

    def close(self):
        self.cam.release()
        self.hands.close()


# =====================================================================
# Game objects
# =====================================================================
class Bird:
    IMGS = BIRD_IMGS
    MAX_ROTATION = 25
    ROT_VEL = 20
    ANIMATION_TIME = 5

    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.tilt = 0
        self.tick_count = 0
        self.vel = 0
        self.height = y
        self.img_count = 0
        self.img = self.IMGS[0]

    def jump(self):
        self.vel = -10.5
        self.tick_count = 0
        self.height = self.y

    def move(self):
        self.tick_count += 1
        d = self.vel * self.tick_count + 1.5 * self.tick_count ** 2

        if d >= 16:
            d = 16
        if d < 0:
            d -= 2

        self.y += d

        if d < 0 or self.y < self.height + 50:
            if self.tilt < self.MAX_ROTATION:
                self.tilt = self.MAX_ROTATION
        else:
            if self.tilt > -90:
                self.tilt -= self.ROT_VEL

    def draw(self, win):
        self.img_count += 1
        if self.img_count < self.ANIMATION_TIME:
            self.img = self.IMGS[0]
        elif self.img_count < self.ANIMATION_TIME * 2:
            self.img = self.IMGS[1]
        elif self.img_count < self.ANIMATION_TIME * 3:
            self.img = self.IMGS[2]
        elif self.img_count < self.ANIMATION_TIME * 4:
            self.img = self.IMGS[1]
        else:
            self.img = self.IMGS[0]
            self.img_count = 0

        if self.tilt <= -80:
            self.img = self.IMGS[1]
            self.img_count = self.ANIMATION_TIME * 2

        rotated = pygame.transform.rotate(self.img, self.tilt)
        rect = rotated.get_rect(center=self.img.get_rect(topleft=(self.x, self.y)).center)
        win.blit(rotated, rect.topleft)

    def get_mask(self):
        return pygame.mask.from_surface(self.img)


class Pipe:
    GAP = 200
    VEL = 5

    def __init__(self, x):
        self.x = x
        self.height = 0
        self.top = 0
        self.bottom = 0
        self.PIPE_TOP = pygame.transform.flip(PIPE_IMG, False, True)
        self.PIPE_BOTTOM = PIPE_IMG
        self.passed = False
        self.set_height()

    def set_height(self):
        self.height = random.randrange(50, 450)
        self.top = self.height - self.PIPE_TOP.get_height()
        self.bottom = self.height + self.GAP

    def move(self):
        self.x -= self.VEL

    def draw(self, win):
        win.blit(self.PIPE_TOP, (self.x, self.top))
        win.blit(self.PIPE_BOTTOM, (self.x, self.bottom))

    def collide(self, bird):
        bird_mask = bird.get_mask()
        top_mask = pygame.mask.from_surface(self.PIPE_TOP)
        bottom_mask = pygame.mask.from_surface(self.PIPE_BOTTOM)

        top_offset = (self.x - bird.x, self.top - round(bird.y))
        bottom_offset = (self.x - bird.x, self.bottom - round(bird.y))

        return bool(bird_mask.overlap(top_mask, top_offset) or
                    bird_mask.overlap(bottom_mask, bottom_offset))


class Base:
    VEL = 5
    WIDTH = BASE_IMG.get_width()
    IMG = BASE_IMG

    def __init__(self, y):
        self.y = y
        self.x1 = 0
        self.x2 = self.WIDTH

    def move(self):
        self.x1 -= self.VEL
        self.x2 -= self.VEL

        if self.x1 + self.WIDTH < 0:
            self.x1 = self.x2 + self.WIDTH
        if self.x2 + self.WIDTH < 0:
            self.x2 = self.x1 + self.WIDTH

    def draw(self, win):
        win.blit(self.IMG, (self.x1, self.y))
        win.blit(self.IMG, (self.x2, self.y))


# =====================================================================
# Drawing + main loop
# =====================================================================
def draw_centered(text, font, y, color=(255, 255, 255)):
    shadow = font.render(text, True, (0, 0, 0))
    label = font.render(text, True, color)
    x = WIN_WIDTH // 2 - label.get_width() // 2
    win.blit(shadow, (x + 2, y + 2))
    win.blit(label, (x, y))


def draw_window(state, bird, pipes, base, score, best, camera):
    win.blit(BG_IMG, (0, 0))

    for pipe in pipes:
        pipe.draw(win)
    base.draw(win)
    bird.draw(win)

    if state == "ready":
        draw_centered("Get Ready!", BIG_FONT, 200)
        draw_centered("Pinch or press SPACE to flap", SMALL_FONT, 290)
    elif state == "playing":
        draw_centered(str(score), BIG_FONT, 40)
    else:
        draw_centered("Game Over", BIG_FONT, 180)
        draw_centered("Score: " + str(score), STAT_FONT, 270)
        draw_centered("Best: " + str(best), STAT_FONT, 330)
        draw_centered("Pinch or press SPACE to restart", SMALL_FONT, 400)

    camera.draw_preview(win)
    pygame.display.update()


def new_game():
    return Bird(150, 350), Base(FLOOR_Y), [Pipe(600)], 0


def main():
    camera = Camera()
    if not camera.available:
        print("Webcam not found - the game will run without the camera preview.")

    clock = pygame.time.Clock()
    bird, base, pipes, score = new_game()
    best = 0
    pinched = False   # remembers if the fingers were already pinched last frame
    state = "ready"  # "ready" -> "playing" -> "dead" -> back to "ready"

    try:
        while True:
            clock.tick(FPS)

            # ---- input: keyboard / mouse ----
            flap = False
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    return
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        return
                    if event.key in (pygame.K_SPACE, pygame.K_UP):
                        flap = True
                if event.type == pygame.MOUSEBUTTONDOWN:
                    flap = True

            # ---- OpenCV: read the webcam each game frame ----
            hand = None                      # always exists, even with no camera frame
            frame = camera.read()
            if frame is not None:
                hand = camera.track(frame)
                camera.set_preview(frame, hand)

            # ---- pinch detection (must be INSIDE the loop, after flap = False) ----
            if hand is not None:
                ratio = pinch_ratio(hand)
                if not pinched and ratio < PINCH_ON:
                    pinched = True
                    flap = True              # fires once, when the pinch begins
                elif pinched and ratio > PINCH_OFF:
                    pinched = False
            else:
                pinched = False              # hand left the frame, so reset

            # ---- update ----
            if state == "ready":
                base.move()
                if flap:
                    state = "playing"
                    bird.jump()

            elif state == "playing":
                if flap:
                    bird.jump()
                bird.move()
                base.move()

                if bird.y < 0:
                    bird.y = 0

                add_pipe = False
                remove = []
                for pipe in pipes:
                    if pipe.collide(bird):
                        state = "dead"
                    if not pipe.passed and pipe.x < bird.x:
                        pipe.passed = True
                        add_pipe = True
                    if pipe.x + pipe.PIPE_TOP.get_width() < 0:
                        remove.append(pipe)
                    pipe.move()

                if add_pipe:
                    score += 1
                    pipes.append(Pipe(600))
                for pipe in remove:
                    pipes.remove(pipe)

                if bird.y + bird.img.get_height() >= FLOOR_Y:
                    bird.y = FLOOR_Y - bird.img.get_height()
                    state = "dead"

                if state == "dead":
                    best = max(best, score)
                    bird.vel = 0
                    bird.tick_count = 0

            else:  # dead
                on_floor = bird.y + bird.img.get_height() >= FLOOR_Y
                if not on_floor:
                    bird.move()
                    if bird.y + bird.img.get_height() >= FLOOR_Y:
                        bird.y = FLOOR_Y - bird.img.get_height()
                elif flap:
                    bird, base, pipes, score = new_game()
                    state = "ready"

            draw_window(state, bird, pipes, base, score, best, camera)
    finally:
        camera.close()
        pygame.quit()


if __name__ == "__main__":
    main()