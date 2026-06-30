/**
 * Air Canvas — Toolbar Controller
 *
 * Binds DOM toolbar elements to application actions.
 */
class ToolbarController {
  constructor(renderer, wsClient, modalController) {
    this.renderer = renderer;
    this.ws = wsClient;
    this.modal = modalController;
    this._bindToolButtons();
    this._bindColorPalette();
    this._bindBrushSize();
  }

  /** Bind tool buttons (pen, eraser, undo, redo, clear, save, fullscreen) */
  _bindToolButtons() {
    document.querySelectorAll('.tool-btn[data-tool]').forEach(btn => {
      btn.addEventListener('click', () => {
        const tool = btn.dataset.tool;
        this._handleToolAction(tool);
      });
    });
  }

  /** Handle tool button clicks */
  _handleToolAction(tool) {
    switch (tool) {
      case 'pen':
        this._activateTool('pen');
        this.renderer.brush.setTool('pen');
        this.renderer.updateCursorSize(this.renderer.brush.size);
        this.ws.send({ type: 'tool', tool: 'pen', color: this.renderer.brush.color });
        break;

      case 'eraser':
        this._activateTool('eraser');
        this.renderer.brush.setTool('eraser');
        this.renderer.updateCursorSize(this.renderer.brush.size);
        this.ws.send({ type: 'tool', tool: 'eraser' });
        break;

      case 'undo':
        this.renderer.undo();
        this.ws.send({ type: 'command', action: 'undo' });
        break;

      case 'redo':
        this.renderer.redo();
        this.ws.send({ type: 'command', action: 'redo' });
        break;

      case 'clear':
        this.modal.show({
          title: 'Clear Canvas',
          message: 'Erase everything on the canvas?',
          placeholder: '',
          confirmText: 'Clear',
          confirmCallback: () => {
            this.renderer.clear();
            this.ws.send({ type: 'command', action: 'clear' });
          },
        });
        break;

      case 'save':
        this.modal.show({
          title: 'Save Drawing',
          message: 'Enter a filename for your drawing.',
          placeholder: 'my_drawing',
          confirmText: 'Save',
          confirmCallback: (filename) => {
            if (!filename) filename = 'canvas_' + Date.now();
            const dataURL = this.renderer.getDataURL();
            fetch('/api/save', {
              method: 'POST',
              headers: { 'Content-Type': 'application/json' },
              body: JSON.stringify({ filename, data: dataURL }),
            })
              .then(r => r.json())
              .then(res => showToast('Saved: ' + res.url, 'success'))
              .catch(() => showToast('Save failed', 'error'));
          },
        });
        break;

      case 'fullscreen':
        if (!document.fullscreenElement) {
          document.documentElement.requestFullscreen();
        } else {
          document.exitFullscreen();
        }
        break;
    }
  }

  /** Public method: activate a tool button (visual highlight) */
  activateTool(toolName) {
    this._activateTool(toolName);
  }

  /** Activate a tool button (visual highlight) */
  _activateTool(toolName) {
    document.querySelectorAll('.tool-btn').forEach(b => b.classList.remove('active'));
    const btn = document.querySelector(`.tool-btn[data-tool="${toolName}"]`);
    if (btn) btn.classList.add('active');
  }

  /** Bind color palette swatches */
  _bindColorPalette() {
    document.querySelectorAll('.color-swatch').forEach(swatch => {
      swatch.addEventListener('click', () => {
        document.querySelectorAll('.color-swatch').forEach(s => s.classList.remove('active'));
        swatch.classList.add('active');

        const color = swatch.dataset.color;
        this.renderer.brush.setColor(color);
        this._activateTool('pen');
        this.ws.send({ type: 'tool', tool: 'pen', color });
      });
    });
  }

  /** Bind brush size slider */
  _bindBrushSize() {
    const slider = document.getElementById('brush-size');
    const display = document.getElementById('size-display');

    slider.addEventListener('input', () => {
      const size = parseInt(slider.value, 10);
      display.textContent = size;
      this.renderer.brush.setSize(size);
      this.renderer.updateCursorSize(size);
      this.ws.send({ type: 'tool', tool: this.renderer.brush.tool, size });
    });
  }
}
