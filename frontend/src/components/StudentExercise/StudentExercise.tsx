import { useState, useEffect, useRef } from 'react';
import { exercisesApi } from '../../services/api';
import type { Exercise, ExerciseResult } from '../../types';

interface StudentExerciseProps {
  studentId: number;
  onComplete?: (results: ExerciseResult[]) => void;
}

export default function StudentExercise({ studentId, onComplete }: StudentExerciseProps) {
  const [exercises, setExercises] = useState<Exercise[]>([]);
  const [currentIndex, setCurrentIndex] = useState(0);
  const [answer, setAnswer] = useState('');
  const [results, setResults] = useState<ExerciseResult[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [sessionComplete, setSessionComplete] = useState(false);
  const startTimeRef = useRef<number>(Date.now());

  useEffect(() => {
    loadSession();
  }, [studentId]);

  const loadSession = async () => {
    try {
      setIsLoading(true);
      const response = await exercisesApi.createSession({
        leerling_id: studentId,
        aantal_oefeningen: 10,
      });
      setExercises(response.data);
      setCurrentIndex(0);
      setResults([]);
      setSessionComplete(false);
      startTimeRef.current = Date.now();
    } catch (error) {
      console.error('Error loading session:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!answer || exercises.length === 0) return;

    const currentExercise = exercises[currentIndex];
    const answerNum = parseFloat(answer);
    const reactietijd = (Date.now() - startTimeRef.current) / 1000;

    try {
      const response = await exercisesApi.submitAnswer(currentExercise.id, {
        oefening_id: currentExercise.id,
        gegeven_antwoord: answerNum,
        reactietijd_seconden: reactietijd,
      });

      const newResults = [...results, response.data];
      setResults(newResults);

      // Move to next exercise
      if (currentIndex < exercises.length - 1) {
        setCurrentIndex(currentIndex + 1);
        setAnswer('');
        startTimeRef.current = Date.now();
      } else {
        // Session complete
        setSessionComplete(true);
        if (onComplete) {
          onComplete(newResults);
        }
      }
    } catch (error) {
      console.error('Error submitting answer:', error);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter') {
      handleSubmit();
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg">Oefeningen laden...</div>
      </div>
    );
  }

  if (sessionComplete) {
    const correct = results.filter(r => r.is_correct).length;
    const total = results.length;
    const percentage = Math.round((correct / total) * 100);

    return (
      <div className="max-w-2xl mx-auto p-6">
        <div className="bg-white rounded-lg shadow-lg p-8 text-center">
          <h2 className="text-3xl font-bold mb-4">Goed gedaan!</h2>
          <div className="text-6xl font-bold mb-4 text-green-600">{correct}/{total}</div>
          <div className="text-2xl mb-6">{percentage}% correct</div>
          
          <div className="space-y-2 mb-6">
            {results.map((result, idx) => (
              <div
                key={idx}
                className={`p-2 rounded ${
                  result.is_correct ? 'bg-green-100' : 'bg-red-100'
                }`}
              >
                {result.is_correct ? '✓' : '✗'} Oefening {idx + 1} - {result.reactietijd_seconden.toFixed(1)}s
              </div>
            ))}
          </div>

          <button
            onClick={loadSession}
            className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700"
          >
            Nieuwe Sessie
          </button>
        </div>
      </div>
    );
  }

  if (exercises.length === 0) {
    return (
      <div className="text-center p-6">
        <p>Geen oefeningen beschikbaar</p>
      </div>
    );
  }

  const currentExercise = exercises[currentIndex];
  const progress = ((currentIndex + 1) / exercises.length) * 100;

  return (
    <div className="max-w-2xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg p-8">
        {/* Progress bar */}
        <div className="mb-6">
          <div className="flex justify-between text-sm mb-2">
            <span>Oefening {currentIndex + 1} van {exercises.length}</span>
            <span>{Math.round(progress)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div
              className="bg-blue-600 h-2 rounded-full transition-all"
              style={{ width: `${progress}%` }}
            />
          </div>
        </div>

        {/* Exercise */}
        <div className="text-center mb-8">
          <div className="text-6xl font-bold mb-4 text-gray-800">
            {currentExercise.vraag}
          </div>
          
          {currentExercise.visuele_ondersteuning && (
            <div className="mb-4">
              <div className="inline-flex gap-2">
                {Array.from({ length: currentExercise.visuele_ondersteuning.aantal || 0 }).map((_, i) => (
                  <div key={i} className="w-8 h-8 bg-blue-500 rounded"></div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* Answer input */}
        <div className="mb-6">
          <input
            type="number"
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            onKeyPress={handleKeyPress}
            autoFocus
            className="w-full text-4xl text-center border-2 border-gray-300 rounded-lg p-4 focus:border-blue-500 focus:outline-none"
            placeholder="?"
          />
        </div>

        {/* Submit button */}
        <button
          onClick={handleSubmit}
          disabled={!answer}
          className="w-full bg-blue-600 text-white text-xl py-4 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          Beantwoorden
        </button>

        {/* Feedback hint */}
        <div className="mt-4 text-sm text-gray-500 text-center">
          Druk op Enter om te beantwoorden
        </div>
      </div>
    </div>
  );
}

