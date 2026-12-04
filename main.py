import time
import keyboard
from hands import see_hands
from process import fisted, calcMean, turn, change

cooldown = 2
lastPressedRestart = 0
lastPressedRepeat = 0
BACK_LOCKOUT = 0.8   
CONFIRM_FRAMES = 8    
nextPulse = 0
PULSE_SCALE =2   
PULSE_MIN, PULSE_MAX = 0.05, 0.4
PULSE_GAP = 0.12    
pulseKey = None
pulseEnd = 0
lastBack = 0
pendingCmd = None
pendingCount = 0

held = {}
def setKey(key, down):
    if held.get(key, False) != down:
        (keyboard.press if down else keyboard.release)(key)
        held[key] = down
        return True
    return False

def filterGesture(cmd):
    global lastBack, pendingCmd, pendingCount
    now = time.monotonic()

    if cmd == "BACK":
        lastBack = now
        pendingCmd, pendingCount = None, 0
        return "BACK"

    if cmd in ("RESTART", "REPEAT"):
        if now - lastBack < BACK_LOCKOUT:
            pendingCmd, pendingCount = None, 0
            return None
        if cmd == pendingCmd:
            pendingCount += 1
        else:
            pendingCmd, pendingCount = cmd, 1
        return cmd if pendingCount >= CONFIRM_FRAMES else None

    pendingCmd, pendingCount = None, 0
    return cmd  

def checkTurn(command):
    global lastPressedRepeat, lastPressedRestart
    now = time.monotonic()
    if command == "BACK":
        setKey("w", False)
        if setKey("s", True):
            print("STOOOOOP")
    elif command == "RESTART":
        if now - lastPressedRestart > cooldown:
            lastPressedRestart = now
            print("RESTARTTTT")
            keyboard.send("t")
    elif command == "REPEAT":
        if now - lastPressedRepeat > cooldown:
            lastPressedRepeat = now
            print("REPEASRTTTT")
            keyboard.send("r")
    else:  # AHEAD
        setKey("s", False)
        if setKey("w", True):
            print("forWARDDDDD")



def steer(whereGo):
    global pulseKey, pulseEnd, nextPulse
    now = time.monotonic()
    if pulseKey and now >= pulseEnd:
        setKey(pulseKey, False)
        pulseKey = None
        nextPulse = now + PULSE_GAP
    if pulseKey is None and whereGo and now >= nextPulse:
        if whereGo[0] == "RIGHT":
            pulseKey = "d"
            print("GOING RIGHT")
        else:
            pulseKey = "a"
            print("GOING LEFT")
        dur = max(PULSE_MIN, min(PULSE_MAX, whereGo[1] * PULSE_SCALE))
        pulseEnd = now + dur
        setKey(pulseKey, True)

def main():
    print("MAIN STARTED - FIXED LOOP")
    stabilityCount = 0
    baselineSet = False
    y1Mean = y2Mean = 0
    lookingPrinted = False

    for hands in see_hands():
        if len(hands) >= 2:
            lookingPrinted = False
            if baselineSet:
                _, y1 = calcMean(hands[0])
                _, y2 = calcMean(hands[1])
                steer(turn(y1Mean, y2Mean, y1, y2))
                cmd = filterGesture(change(hands))
                if cmd:
                    checkTurn(cmd)
            elif fisted(hands[0]) and fisted(hands[1]):
                stabilityCount += 1
                print(f"Holding fists... {stabilityCount}/30")
                if stabilityCount >= 30:
                    _, y1Mean = calcMean(hands[0])
                    _, y2Mean = calcMean(hands[1])
                    baselineSet = True
                    keyboard.press("w")
                    held["w"] = True
                    print("BASELINE LOCKED. RUNNING.")
        else:
            setKey("a", False)
            setKey("d", False)
            if not lookingPrinted:
                print("Looking for two hands...")
                lookingPrinted = True

if __name__ == "__main__":
    main()