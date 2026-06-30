/**
 * Air Canvas — Modal Dialog Controller
 *
 * Generic modal dialog with input support.
 * Used for save-as, confirmations, and settings.
 */
class ModalController {
  constructor() {
    this.overlay = document.getElementById('modal-overlay');
    this.title = document.getElementById('modal-title');
    this.message = document.getElementById('modal-message');
    this.input = document.getElementById('modal-input');
    this.confirmBtn = document.getElementById('modal-confirm');
    this.cancelBtn = document.getElementById('modal-cancel');

    this._callback = null;
    this._bindEvents();
  }

  /** Show a modal with a custom title, message, and input placeholder */
  show({ title, message, placeholder = '', confirmText = 'Confirm', confirmCallback = null }) {
    this.title.textContent = title;
    this.message.textContent = message;
    this.input.placeholder = placeholder;
    this.input.value = '';
    this.confirmBtn.textContent = confirmText;
    this._callback = confirmCallback;
    this.overlay.classList.remove('hidden');
    this.input.focus();
  }

  /** Hide the modal */
  hide() {
    this.overlay.classList.add('hidden');
    this._callback = null;
  }

  /** Bind overlay and button events */
  _bindEvents() {
    // Confirm
    this.confirmBtn.addEventListener('click', () => {
      const value = this.input.value.trim();
      if (this._callback) this._callback(value);
      this.hide();
    });

    // Cancel
    this.cancelBtn.addEventListener('click', () => this.hide());

    // Close on overlay click
    this.overlay.addEventListener('click', (e) => {
      if (e.target === this.overlay) this.hide();
    });

    // Enter key to confirm
    this.input.addEventListener('keydown', (e) => {
      if (e.key === 'Enter') this.confirmBtn.click();
      if (e.key === 'Escape') this.hide();
    });
  }
}
