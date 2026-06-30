/**
 * Air Canvas — Client-Side Gesture Interpreter
 *
 * Maps gesture names to human-readable labels and provides
 * visual feedback helpers (toast messages, mode changes).
 */
const GESTURE_LABELS = {
  open_palm:     'Open Palm — Clear Canvas',
  fist:          'Fist — Eraser Mode',
  victory:       'Victory — Undo',
  thumbs_up:     'Thumbs Up — Save Drawing',
  three_fingers: 'Three Fingers — New Canvas',
  pinch:         'Pinch — Color Picker',
};

const GESTURE_ICONS = {
  open_palm:     '✋',
  fist:          '✊',
  victory:       '✌️',
  thumbs_up:     '👍',
  three_fingers: '🤟',
  pinch:         '🤏',
};
