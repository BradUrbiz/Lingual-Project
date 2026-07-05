// FLASHCARDFLIP - Warm Brutalism Edition

import { useReducer, useEffect, useRef } from 'react';
import { m, AnimatePresence } from 'framer-motion';
import { X, Trophy, Sparkles } from 'lucide-react';
import { Button } from '@/components/ui';
import { useLanguage } from '@/contexts/LanguageContext';

interface Flashcard {
  korean: string;
  english: string;
}

interface FlashcardFlipProps {
  flashcards: Flashcard[];
  dir: 'ltr' | 'rtl';
  onClose: () => void;
}

type FlashcardState = {
  currentIndex: number;
  answer: string;
  score: number;
  showResult: 'correct' | 'wrong' | null;
  gameOver: boolean;
};

type FlashcardAction =
  | { type: 'answerChanged'; answer: string }
  | { type: 'submit'; isCorrect: boolean }
  | { type: 'advance' }
  | { type: 'finish' };

const INITIAL_FLASHCARD_STATE: FlashcardState = {
  currentIndex: 0,
  answer: '',
  score: 0,
  showResult: null,
  gameOver: false,
};

function flashcardReducer(state: FlashcardState, action: FlashcardAction): FlashcardState {
  switch (action.type) {
    case 'answerChanged':
      return { ...state, answer: action.answer };
    case 'submit':
      return {
        ...state,
        score: action.isCorrect ? state.score + 1 : state.score,
        showResult: action.isCorrect ? 'correct' : 'wrong',
      };
    case 'advance':
      return {
        ...state,
        currentIndex: state.currentIndex + 1,
        answer: '',
        showResult: null,
      };
    case 'finish':
      return {
        ...state,
        answer: '',
        showResult: null,
        gameOver: true,
      };
    default:
      return state;
  }
}

export function FlashcardFlip({ flashcards, dir, onClose }: FlashcardFlipProps) {
  const { t } = useLanguage();
  const [flashcardState, dispatchFlashcard] = useReducer(
    flashcardReducer,
    INITIAL_FLASHCARD_STATE
  );
  const { currentIndex, answer, score, showResult, gameOver } = flashcardState;
  const inputRef = useRef<HTMLInputElement>(null);

  const currentCard = flashcards[currentIndex];

  useEffect(() => {
    inputRef.current?.focus();
  }, [currentIndex]);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();

    const isCorrect = answer.toLowerCase().trim() === currentCard.english.toLowerCase().trim();
    dispatchFlashcard({ type: 'submit', isCorrect });

    setTimeout(() => {
      if (currentIndex + 1 >= flashcards.length) {
        dispatchFlashcard({ type: 'finish' });
      } else {
        dispatchFlashcard({ type: 'advance' });
      }
    }, 1000);
  };

  if (gameOver) {
    const percentage = Math.round((score / flashcards.length) * 100);
    return (
      <m.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        exit={{ opacity: 0 }}
        className="fixed inset-0 bg-foreground/60 flex items-center justify-center z-50 p-4"
        onClick={onClose}
      >
        <m.div
          initial={{ scale: 0.9, opacity: 0 }}
          animate={{ scale: 1, opacity: 1 }}
          className="bg-card rounded-2xl border-3 border-foreground shadow-stamp p-8 max-w-md w-full text-center"
          onClick={(e) => e.stopPropagation()}
        >
          <div className="size-16 rounded-2xl bg-accent text-accent-foreground border-2 border-foreground flex items-center justify-center mx-auto mb-6 shadow-stamp-sm">
            <Trophy size={32} strokeWidth={2.5} />
          </div>
          <h2 className="text-3xl font-display font-bold text-foreground mb-2">{t('app.games.result.allDone') || 'All done!'}</h2>
          <p className="text-muted-foreground mb-6">Great effort on this practice session</p>

          <div className="bg-secondary rounded-xl border-2 border-border p-6 mb-6">
            <p className="text-5xl font-display font-bold text-primary mb-2">
              {score}/{flashcards.length}
            </p>
            <p className="text-sm text-muted-foreground font-medium">
              {percentage}% accuracy
            </p>
          </div>

          <Button onClick={onClose} className="w-full">
            Close
          </Button>
        </m.div>
      </m.div>
    );
  }

  return (
    <m.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="fixed inset-0 bg-foreground/60 flex items-center justify-center z-50 p-4"
      dir={dir}
    >
      <m.div
        initial={{ scale: 0.9, opacity: 0 }}
        animate={{ scale: 1, opacity: 1 }}
        className="bg-card rounded-2xl border-3 border-foreground shadow-stamp p-8 max-w-md w-full"
        onClick={(e) => e.stopPropagation()}
      >
        {/* Header */}
        <div className="flex items-center justify-between gap-4 mb-6">
          <div className="flex items-center gap-3">
            <div className="size-10 rounded-xl bg-primary/10 text-primary border-2 border-primary/30 flex items-center justify-center">
              <Sparkles size={20} strokeWidth={2.5} />
            </div>
            <div>
              <p className="text-xs uppercase tracking-wider text-muted-foreground font-semibold">Card</p>
              <p className="font-display font-bold text-foreground">
                {currentIndex + 1} of {flashcards.length}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="bg-success/10 text-success px-3 py-1.5 rounded-lg border border-success/20">
              <span className="text-sm font-bold">
                {(t('app.games.result.correctChip') || '{n}/{m} correct')
                  .replace('{n}', String(score))
                  .replace('{m}', String(flashcards.length))}
              </span>
            </div>
            <button type="button"
              onClick={onClose}
              className="p-2 text-muted-foreground hover:text-foreground hover:bg-secondary rounded-xl border-2 border-transparent hover:border-border transition-colors"
            >
              <X size={24} strokeWidth={2.5} />
            </button>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="h-2 w-full rounded-lg bg-secondary border border-border overflow-hidden mb-6">
          <m.div
            className="h-full bg-primary rounded-lg"
            initial={{ width: 0 }}
            animate={{ width: `${((currentIndex + 1) / flashcards.length) * 100}%` }}
            transition={{ type: 'spring', stiffness: 300, damping: 30 }}
          />
        </div>

        {/* Flashcard */}
        <AnimatePresence mode="wait">
          <m.div
            key={currentIndex}
            initial={{ x: 50, opacity: 0 }}
            animate={{ x: 0, opacity: 1 }}
            exit={{ x: -50, opacity: 0 }}
            className={`
              rounded-xl p-8 mb-6 text-center border-2 transition-colors
              ${showResult === 'correct' ? 'bg-success/10 border-success' : ''}
              ${showResult === 'wrong' ? 'bg-destructive/10 border-destructive' : ''}
              ${!showResult ? 'bg-secondary border-border' : ''}
            `}
          >
            <p className="text-4xl font-display font-bold text-foreground mb-4">
              {currentCard.korean}
            </p>
            {showResult === 'wrong' && (
              <p className="text-lg text-destructive font-semibold">
                Correct: {currentCard.english}
              </p>
            )}
            {showResult === 'correct' && (
              <p className="text-lg text-success font-semibold">
                Correct!
              </p>
            )}
          </m.div>
        </AnimatePresence>

        {/* Input */}
        <form onSubmit={handleSubmit}>
          <input
            ref={inputRef}
            aria-label="Flashcard answer"
            type="text"
            value={answer}
            onChange={(e) => dispatchFlashcard({ type: 'answerChanged', answer: e.target.value })}
            placeholder="Type the English translation..."
            disabled={showResult !== null}
            className="w-full px-4 py-3 text-lg bg-card border-2 border-border rounded-xl focus:border-primary focus:outline-none disabled:bg-secondary disabled:text-muted-foreground font-medium placeholder:text-muted-foreground transition-colors text-start"
          />
          <Button
            type="submit"
            disabled={!answer.trim() || showResult !== null}
            className="w-full mt-4"
          >
            Submit Answer
          </Button>
        </form>
      </m.div>
    </m.div>
  );
}

// FLASHCARDFLIP
