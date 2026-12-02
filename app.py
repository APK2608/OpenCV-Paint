import sys
import time
import cv2
import mediapipe as mp
import numpy as np

def run_desktop_app():
    # Initialize webcam
    cap = cv2.VideoCapture(0)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Initialize MediaPipe Hands
    mp_hands = mp.solutions.hands
    hands = mp_hands.Hands(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.6,
    )
    mp_draw = mp.solutions.drawing_utils
    draw_spec_points = mp_draw.DrawingSpec(color=(0, 0, 255), thickness=-1, circle_radius=5)
    draw_spec_lines = mp_draw.DrawingSpec(color=(255, 255, 255), thickness=2)

    # Color definitions (BGR format matching reference)
    PALETTE = [
        {"name": "Cyan", "bgr": (255, 230, 50)},
        {"name": "Green", "bgr": (70, 200, 60)},
        {"name": "Purple", "bgr": (220, 60, 180)},
        {"name": "Red", "bgr": (40, 40, 240)},
        {"name": "Blue", "bgr": (240, 120, 40)},
        {"name": "Lime", "bgr": (50, 240, 160)},
        {"name": "Yellow", "bgr": (30, 220, 245)},
    ]

    current_color = PALETTE[2]["bgr"]  # Purple default (as shown in reference image)
    current_color_name = "Purple"
    brush_thickness = 10
    eraser_thickness = 50
    is_eraser = False

    canvas = None
    prev_x, prev_y = 0, 0

    header_height = 80
    window_name = "video"
    cv2.namedWindow(window_name, cv2.WINDOW_NORMAL)

    print("=== OpenCV Air Painter Started ===")
    print("Gestures:")
    print(" - 2 fingers up (Index + Middle): Selection mode (hover over toolbar to pick color / clear / eraser)")
    print(" - 1 finger up (Index only): Drawing mode")
    print("Keyboard shortcuts:")
    print(" - [c] Clear canvas | [e] Toggle eraser | [s] Save screenshot | [q/Esc] Quit")

    while True:
        success, frame = cap.read()
        if not success:
            print("Failed to read webcam frame.")
            break

        # Flip horizontally for natural mirror feel
        frame = cv2.flip(frame, 1)
        h, w = frame.shape[:2]

        if canvas is None or canvas.shape != frame.shape:
            canvas = np.zeros_like(frame)

        # Convert to RGB for MediaPipe
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)

        mode_text = "No Hand Detected"
        mode_color = (120, 120, 120)

        # Calculate button dimensions dynamically based on frame width
        num_palette = len(PALETTE)
        total_buttons = num_palette + 2  # palette + Eraser + Clear
        btn_margin = 6
        btn_w = int((w - 180) / total_buttons)
        btn_h = header_height - 14

        # Track landmarks if hand is detected
        if results.multi_hand_landmarks:
            hand_landmarks = results.multi_hand_landmarks[0]
            mp_draw.draw_landmarks(
                frame,
                hand_landmarks,
                mp_hands.HAND_CONNECTIONS,
                draw_spec_points,
                draw_spec_lines,
            )

            lm = hand_landmarks.landmark
            # Get key coordinates (pixel values)
            x1, y1 = int(lm[8].x * w), int(lm[8].y * h)    # Index finger tip
            x2, y2 = int(lm[12].x * w), int(lm[12].y * h)  # Middle finger tip

            # Check which fingers are up
            # Landmark TIP y < Landmark PIP y means finger is extended upward
            index_up = lm[8].y < lm[6].y
            middle_up = lm[12].y < lm[10].y

            # 1. SELECTION / HOVER MODE: Index AND Middle fingers are up
            if index_up and middle_up:
                prev_x, prev_y = 0, 0  # Stop drawing
                mode_text = "Selection Mode"
                mode_color = (0, 220, 255)

                # Draw hover indicator between the two finger tips
                mid_x, mid_y = (x1 + x2) // 2, (y1 + y2) // 2
                cv2.circle(frame, (mid_x, mid_y), 12, (0, 255, 255), cv2.FILLED)
                cv2.circle(frame, (mid_x, mid_y), 15, (255, 255, 255), 2)

                # Check if fingers are in the top header toolbar
                if mid_y < header_height:
                    for i, p in enumerate(PALETTE):
                        bx1 = btn_margin + i * btn_w
                        bx2 = bx1 + btn_w - btn_margin
                        if bx1 <= mid_x <= bx2:
                            current_color = p["bgr"]
                            current_color_name = p["name"]
                            is_eraser = False
                            break

                    # Eraser button
                    eraser_bx1 = btn_margin + num_palette * btn_w
                    eraser_bx2 = eraser_bx1 + btn_w - btn_margin
                    if eraser_bx1 <= mid_x <= eraser_bx2:
                        is_eraser = True

                    # Clear button
                    clear_bx1 = btn_margin + (num_palette + 1) * btn_w
                    clear_bx2 = clear_bx1 + btn_w - btn_margin
                    if clear_bx1 <= mid_x <= clear_bx2:
                        canvas[:] = 0

            # 2. DRAWING MODE: Index finger is UP, Middle finger is DOWN
            elif index_up and not middle_up:
                mode_text = "Eraser Mode" if is_eraser else "Drawing Mode"
                mode_color = (40, 40, 255) if is_eraser else current_color

                active_color = (0, 0, 0) if is_eraser else current_color
                thickness = eraser_thickness if is_eraser else brush_thickness

                # Draw brush tip cursor
                cv2.circle(frame, (x1, y1), max(6, thickness // 2), (255, 255, 255), 2)
                cv2.circle(frame, (x1, y1), max(4, thickness // 2 - 2), mode_color, cv2.FILLED)

                if y1 > header_height:  # Do not draw on top of toolbar
                    if prev_x == 0 and prev_y == 0:
                        prev_x, prev_y = x1, y1

                    cv2.line(canvas, (prev_x, prev_y), (x1, y1), active_color, thickness, cv2.LINE_AA)
                    prev_x, prev_y = x1, y1
                else:
                    prev_x, prev_y = 0, 0

            else:
                prev_x, prev_y = 0, 0
                mode_text = "Paused"
                mode_color = (180, 180, 180)
        else:
            prev_x, prev_y = 0, 0

        # Merge canvas with webcam video cleanly
        # Create inverse mask from canvas so strokes are vibrant and opaque on top of webcam
        canvas_gray = cv2.cvtColor(canvas, cv2.COLOR_BGR2GRAY)
        _, mask_inv = cv2.threshold(canvas_gray, 20, 255, cv2.THRESH_BINARY_INV)
        mask_inv = cv2.cvtColor(mask_inv, cv2.COLOR_GRAY2BGR)

        frame = cv2.bitwise_and(frame, mask_inv)
        frame = cv2.bitwise_or(frame, canvas)

        # Draw Top Navigation Toolbar
        # Semi-transparent background banner for toolbar
        header_overlay = frame.copy()
        cv2.rectangle(header_overlay, (0, 0), (w, header_height), (35, 35, 45), cv2.FILLED)
        cv2.addWeighted(header_overlay, 0.85, frame, 0.15, 0, frame)

        # Draw color palette buttons
        for i, p in enumerate(PALETTE):
            bx1 = btn_margin + i * btn_w
            by1 = 8
            bx2 = bx1 + btn_w - btn_margin
            by2 = by1 + btn_h

            cv2.rectangle(frame, (bx1, by1), (bx2, by2), p["bgr"], cv2.FILLED)
            # Active selection highlight border
            border_color = (255, 255, 255) if (not is_eraser and current_color_name == p["name"]) else (100, 100, 100)
            border_thick = 3 if (not is_eraser and current_color_name == p["name"]) else 1
            cv2.rectangle(frame, (bx1, by1), (bx2, by2), border_color, border_thick)

        # Eraser button
        e_bx1 = btn_margin + num_palette * btn_w
        e_by1 = 8
        e_bx2 = e_bx1 + btn_w - btn_margin
        e_by2 = e_by1 + btn_h
        cv2.rectangle(frame, (e_bx1, e_by1), (e_bx2, e_by2), (60, 40, 110), cv2.FILLED)
        e_border = (255, 255, 255) if is_eraser else (100, 100, 100)
        e_thick = 3 if is_eraser else 1
        cv2.rectangle(frame, (e_bx1, e_by1), (e_bx2, e_by2), e_border, e_thick)
        cv2.putText(frame, "Eraser", (e_bx1 + 10, e_by1 + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

        # Clear button
        c_bx1 = btn_margin + (num_palette + 1) * btn_w
        c_by1 = 8
        c_bx2 = c_bx1 + btn_w - btn_margin
        c_by2 = c_by1 + btn_h
        cv2.rectangle(frame, (c_bx1, c_by1), (c_bx2, c_by2), (50, 50, 50), cv2.FILLED)
        cv2.rectangle(frame, (c_bx1, c_by1), (c_bx2, c_by2), (100, 100, 100), 1)
        cv2.putText(frame, "Clear", (c_bx1 + 14, c_by1 + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2, cv2.LINE_AA)

        # Status / Pen Badge on Top Right
        badge_x1 = w - 160
        badge_y1 = 8
        badge_x2 = w - 10
        badge_y2 = 8 + btn_h
        cv2.rectangle(frame, (badge_x1, badge_y1), (badge_x2, badge_y2), (25, 25, 25), cv2.FILLED)
        active_border = (0, 0, 255) if is_eraser else current_color
        cv2.rectangle(frame, (badge_x1, badge_y1), (badge_x2, badge_y2), active_border, 2)
        badge_label = "Eraser" if is_eraser else "Pen"
        cv2.putText(frame, badge_label, (badge_x1 + 35, badge_y1 + 42), cv2.FONT_HERSHEY_SIMPLEX, 0.75, (255, 255, 255), 2, cv2.LINE_AA)

        # Bottom info strip
        cv2.putText(frame, f"Mode: {mode_text}", (15, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.65, mode_color, 2, cv2.LINE_AA)
        cv2.putText(frame, "[C] Clear | [E] Eraser | [S] Save | [Q] Quit", (w - 430, h - 20), cv2.FONT_HERSHEY_SIMPLEX, 0.52, (200, 200, 200), 1, cv2.LINE_AA)

        cv2.imshow(window_name, frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # q or Esc to quit
            break
        elif key == ord('c'):
            canvas[:] = 0
        elif key == ord('e'):
            is_eraser = not is_eraser
        elif key == ord('s'):
            filename = f"air_painting_{int(time.time())}.png"
            cv2.imwrite(filename, frame)
            print(f"Saved snapshot to {filename}")
        elif key == ord('+') or key == ord('='):
            brush_thickness = min(40, brush_thickness + 2)
        elif key == ord('-') or key == ord('_'):
            brush_thickness = max(2, brush_thickness - 2)

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_desktop_app()
