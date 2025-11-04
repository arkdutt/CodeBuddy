// script.js
// Calculator logic: handle button clicks, keyboard input, perform calculations,
// update the display, and provide clear (C) and backspace (←) functionality.

document.addEventListener('DOMContentLoaded', () => {
  const display = document.getElementById('display');
  const buttonsContainer = document.getElementById('buttons');

  // Helper to append characters to the display
  const appendToDisplay = (char) => {
    // Prevent multiple leading zeros (e.g., "00") unless after a decimal point
    if (display.value === '0' && char !== '.' && !/[+\-*/]/.test(char)) {
      display.value = char;
    } else {
      display.value += char;
    }
  };

  // Helper to clear the display
  const clearDisplay = () => {
    display.value = '';
  };

  // Helper to delete the last character (backspace)
  const backspace = () => {
    display.value = display.value.slice(0, -1);
  };

  // Helper to evaluate the current expression safely and handle division by zero
  const evaluateExpression = () => {
    const expr = display.value;
    if (!expr) return;
    try {
      // Use Function constructor instead of eval for a slightly safer execution
      // It will throw if the expression is invalid.
      const result = Function(`'use strict'; return (${expr})`)();

      // Detect division by zero (result will be Infinity or -Infinity) or NaN
      if (result === Infinity || result === -Infinity || Number.isNaN(result)) {
        throw new Error('Division by zero');
      }

      display.value = String(result);
    } catch (e) {
      // If evaluation fails (syntax error, division by zero, etc.), show an error indicator briefly
      const previous = display.value;
      display.value = 'Error';
      setTimeout(() => {
        display.value = previous;
      }, 1500);
    }
  };

  // Process a key/value coming from either a click or keyboard event
  const processInput = (key) => {
    switch (key) {
      case 'C':
        clearDisplay();
        break;
      case '←':
      case 'Backspace':
        backspace();
        break;
      case '=':
      case 'Enter':
        evaluateExpression();
        break;
      case '+':
      case '-':
      case '*':
      case '/':
        // Avoid two consecutive operators – replace the last one
        if (/[+\-*/]$/.test(display.value)) {
          display.value = display.value.slice(0, -1) + key;
        } else {
          appendToDisplay(key);
        }
        break;
      case '.':
        // Prevent multiple decimals in the current number segment
        const parts = display.value.split(/[+\-*/]/);
        const lastPart = parts[parts.length - 1];
        if (!lastPart.includes('.')) {
          appendToDisplay('.');
        }
        break;
      default:
        // Digits and any other printable characters
        if (/^[0-9]$/.test(key)) {
          appendToDisplay(key);
        }
        break;
    }
  };

  // Click handling for calculator buttons
  buttonsContainer.addEventListener('click', (e) => {
    const btn = e.target.closest('button');
    if (!btn) return;
    const key = btn.getAttribute('data-key');
    if (key) {
      processInput(key);
    }
  });

  // Keyboard handling – map physical keys to calculator actions
  document.addEventListener('keydown', (e) => {
    // Ignore key presses when focus is on the display (it is readonly, but just in case)
    if (e.target !== document.body && e.target !== document.documentElement) return;

    const keyMap = {
      'Enter': '=',
      '=': '=',
      'Backspace': 'Backspace',
      'Delete': 'C',
      'Escape': 'C',
      'c': 'C',
      'C': 'C',
      'ArrowLeft': '←',
      'ArrowRight': null, // ignore
    };

    let key = e.key;
    if (Object.prototype.hasOwnProperty.call(keyMap, key)) {
      key = keyMap[key];
    }

    // Allow numeric keypad keys (e.key already gives the character)
    if (key && key.length === 1) {
      processInput(key);
      e.preventDefault();
    } else if (key) {
      processInput(key);
      e.preventDefault();
    }
  });
});
