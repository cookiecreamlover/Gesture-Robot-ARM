# gesture robot arm

This is a small camera-control experiment for a robotic arm. The camera watches one hand and turns its movement into arm commands.

The current idea is simple:

- Move the hand left or right to move the arm left or right.
- Move the hand up or down to move it up or down.
- Move in between those directions to get diagonal movement.
- Move the hand closer or farther away to change the third direction.
- Rotate the palm to rotate the end effector.

The program uses MediaPipe for the hand landmarks and OpenCV for the camera window. It starts in dry-run mode, so it only prints commands and does not move a robot. Serial output is included for when an Arduino or another arm controller is connected.

## Run it

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python main.py
```

Keep the palm still while the program calibrates. After that, an open palm enables motion. If the hand disappears or the palm is not open, a stop command is sent. Press `r` to calibrate again and `q` to quit.

To send commands to a serial controller, use a low speed first:

```bash
python main.py --serial-port /dev/ttyACM0 --speed-xy 0.05 --speed-z 0.05 --speed-depth 0.03 --speed-roll 0.10
```

The serial message is one JSON object per line. The controller receiving it still needs to add the arm-specific servo code, inverse kinematics, joint limits, and emergency stop.

## Test the movement logic

The tests do not need a camera or a robot:

```bash
python -m unittest discover -s test -p 'test_*.py' -v
```

## Current limitations

This is a prototype. The hand-size method for forward and backward movement is only an estimate and is not a real distance measurement. The exact arm commands depend on the robot being used. Test with the motors disconnected or at very low speed first, and keep a physical emergency stop nearby.
