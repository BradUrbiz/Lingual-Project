import { fireEvent, render, screen } from '@testing-library/react';
import { ChatInput } from './ChatInput';

describe('ChatInput', () => {
  it('exposes a focusable textbox by its visible prompt', () => {
    render(
      <ChatInput
        value=""
        onChange={vi.fn()}
        onSend={vi.fn()}
        placeholder="Type a message..."
      />
    );

    expect(screen.getByRole('textbox', { name: 'Type a message...' })).toBeEnabled();
  });

  it('sends on Enter when text is present', () => {
    const onSend = vi.fn();
    render(
      <ChatInput
        value="hello"
        onChange={vi.fn()}
        onSend={onSend}
        placeholder="Type a message..."
      />
    );

    fireEvent.keyDown(screen.getByRole('textbox', { name: 'Type a message...' }), {
      key: 'Enter',
    });

    expect(onSend).toHaveBeenCalledTimes(1);
  });
});
