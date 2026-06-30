/**
 * Air Canvas — Undo/Redo History Manager
 *
 * Stores snapshots of the canvas after each completed stroke.
 * Supports undo, redo, and capacity limiting.
 */
class HistoryManager {
  constructor(maxLevels = 50) {
    this.maxLevels = maxLevels;
    this.undoStack = [];   // Previous states (oldest first)
    this.redoStack = [];   // Undone states
  }

  /** Save a canvas ImageData as a new history entry */
  push(imageData) {
    this.undoStack.push(imageData);
    // Discard oldest if we exceed max
    if (this.undoStack.length > this.maxLevels) {
      this.undoStack.shift();
    }
    // A new stroke invalidates redo
    this.redoStack = [];
  }

  /** Restore the previous state; returns ImageData or null */
  undo() {
    if (this.undoStack.length === 0) return null;

    // Current state goes to redo
    const current = this.undoStack.pop();
    if (current) this.redoStack.push(current);

    // Return the previous state (or null if none left)
    return this.undoStack.length > 0
      ? this.undoStack[this.undoStack.length - 1]
      : null;
  }

  /** Restore a previously undone state; returns ImageData or null */
  redo() {
    if (this.redoStack.length === 0) return null;

    const state = this.redoStack.pop();
    if (state) this.undoStack.push(state);

    return state;
  }

  /** Check if undo is available */
  canUndo() {
    return this.undoStack.length > 1;  // Need at least one past state
  }

  /** Check if redo is available */
  canRedo() {
    return this.redoStack.length > 0;
  }

  /** Reset all history */
  clear() {
    this.undoStack = [];
    this.redoStack = [];
  }

  /** Get current history depth */
  get length() {
    return this.undoStack.length;
  }
}
