"""Main camera loop for the gesture-controlled arm."""
import argparse
import json
import time
import cv2
from arm.controller import ArmController
from arm.transport import DryRun, SerialLink
from camera.hand_tracker import HandTracker


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--camera', type=int, default=0)
    parser.add_argument('--serial-port', default=None)
    parser.add_argument('--baud', type=int, default=115200)
    parser.add_argument('--calibration-seconds', type=float, default=2.0)
    parser.add_argument('--speed-xy', type=float, default=0.15)
    parser.add_argument('--speed-z', type=float, default=0.15)
    parser.add_argument('--speed-depth', type=float, default=0.10)
    parser.add_argument('--speed-roll', type=float, default=0.40)
    args = parser.parse_args()

    cap = cv2.VideoCapture(args.camera)
    if not cap.isOpened():
        raise RuntimeError(f'Could not open camera {args.camera}')
    controller = ArmController(speed_xy=args.speed_xy, speed_z=args.speed_z,
                               speed_depth=args.speed_depth,
                               speed_roll=args.speed_roll)
    output = SerialLink(args.serial_port, args.baud) if args.serial_port else DryRun()
    tracker = HandTracker()
    samples = []
    start = time.monotonic()
    calibrated = False

    try:
        while True:
            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            hand = tracker.read(frame)
            if hand is None:
                command = controller.stop()
                status = 'STOPPED: no hand'
            elif not calibrated:
                samples.append(hand)
                remaining = max(0.0, args.calibration_seconds - (time.monotonic() - start))
                status = f'CALIBRATING: keep hand still ({remaining:.1f}s)'
                command = controller.stop()
                if remaining <= 0 and samples:
                    count = len(samples)
                    n = type(samples[0])(
                        x=sum(s.x for s in samples) / count,
                        y=sum(s.y for s in samples) / count,
                        palm_size=sum(s.palm_size for s in samples) / count,
                        roll=sum(s.roll for s in samples) / count,
                        open_palm=True,
                    )
                    controller.calibrate(n)
                    calibrated = True
            elif hand.open_palm:
                command = controller.update(hand)
                status = 'ACTIVE: open palm'
            else:
                command = controller.stop()
                status = 'STOPPED: close/open palm state not active'

            output.send(command)
            cv2.putText(frame, status, (20, 35), cv2.FONT_HERSHEY_SIMPLEX,
                        0.7, (0, 220, 0) if command.enabled else (0, 0, 255), 2)
            cv2.putText(frame, 'R recalibrate | Q quit', (20, frame.shape[0]-20),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (240, 240, 240), 2)
            cv2.imshow('Gesture Arm', frame)
            key = cv2.waitKey(1) & 0xFF
            if key in (ord('q'), 27):
                break
            if key == ord('r'):
                calibrated = False
                samples.clear()
                start = time.monotonic()
    finally:
        output.send(controller.stop())
        output.close()
        tracker.close()
        cap.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
