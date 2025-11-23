import { useState, useEffect, useRef } from 'react';
import { numberSenseApi } from '../../services/api';

interface NumberSenseAssessmentProps {
  studentId: number;
  assessmentType: string;
  templateId?: number;
  onComplete?: (result: any) => void;
}

export default function NumberSenseAssessment({
  studentId,
  assessmentType,
  templateId,
  onComplete
}: NumberSenseAssessmentProps) {
  const [assessment, setAssessment] = useState<any>(null);
  const [answer, setAnswer] = useState('');
  const [submitted, setSubmitted] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const startTimeRef = useRef<number>(Date.now());

  useEffect(() => {
    loadAssessment();
  }, [studentId, assessmentType, templateId]);

  const loadAssessment = async () => {
    try {
      setIsLoading(true);
      const response = await numberSenseApi.createAssessment(
        studentId,
        assessmentType,
        templateId
      );
      setAssessment(response.data);
      setAnswer('');
      setSubmitted(false);
      startTimeRef.current = Date.now();
    } catch (error) {
      console.error('Error loading assessment:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = async () => {
    if (!answer || !assessment) return;

    const answerNum = parseFloat(answer);

    try {
      const response = await numberSenseApi.submitAssessment(
        studentId,
        assessment,
        answerNum,
        templateId
      );

      setSubmitted(true);
      if (onComplete) {
        onComplete(response.data);
      }
    } catch (error) {
      console.error('Error submitting assessment:', error);
    }
  };

  if (isLoading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg">Assessment laden...</div>
      </div>
    );
  }

  if (!assessment) {
    return <div>Geen assessment beschikbaar</div>;
  }

  if (submitted) {
    return (
      <div className="max-w-2xl mx-auto p-6">
        <div className="bg-green-50 border border-green-200 rounded-lg p-8 text-center">
          <h2 className="text-2xl font-bold mb-4">Goed gedaan!</h2>
          <button
            onClick={loadAssessment}
            className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700"
          >
            Volgende Assessment
          </button>
        </div>
      </div>
    );
  }

  const renderVisualization = () => {
    if (!assessment.visualisatie) return null;

    const vis = assessment.visualisatie;

    if (vis.type === 'blokjes') {
      return (
        <div className="mb-6">
          <div className="text-lg font-semibold mb-4">{assessment.vraag}</div>
          <div className="flex gap-2 flex-wrap justify-center">
            {/* Show blocks for a */}
            {Array.from({ length: vis.a }).map((_, i) => (
              <div key={`a-${i}`} className="w-12 h-12 bg-blue-500 rounded"></div>
            ))}
            <div className="text-2xl font-bold">+</div>
            {/* Show blocks for b */}
            {Array.from({ length: vis.b }).map((_, i) => (
              <div key={`b-${i}`} className="w-12 h-12 bg-green-500 rounded"></div>
            ))}
            <div className="text-2xl font-bold">=</div>
            <div className="text-2xl font-bold">?</div>
          </div>
        </div>
      );
    }

    if (vis.type === 'aantal_lijn') {
      return (
        <div className="mb-6">
          <div className="text-lg font-semibold mb-4">{assessment.vraag}</div>
          <div className="relative w-full h-16 bg-gray-100 rounded-lg p-4">
            <div className="flex justify-between text-sm">
              {Array.from({ length: Math.ceil(vis.max / 10) + 1 }).map((_, i) => (
                <div key={i} className="flex flex-col items-center">
                  <div className="w-1 h-4 bg-gray-400"></div>
                  <span className="mt-1">{i * 10}</span>
                </div>
              ))}
            </div>
            <div
              className="absolute top-4 w-4 h-4 bg-red-500 rounded-full cursor-pointer"
              style={{ left: `${(vis.getal / vis.max) * 100}%` }}
              title={`Klik op ${vis.getal}`}
            ></div>
          </div>
        </div>
      );
    }

    if (vis.type === '10_raam') {
      return (
        <div className="mb-6">
          <div className="text-lg font-semibold mb-4">{assessment.vraag}</div>
          <div className="flex gap-4 justify-center">
            {Array.from({ length: Math.ceil(vis.getal / 10) }).map((_, frameIndex) => {
              const isLast = frameIndex === Math.ceil(vis.getal / 10) - 1;
              const filled = isLast ? vis.rest : 10;
              return (
                <div key={frameIndex} className="grid grid-cols-2 gap-1 w-24 h-24 border-2 border-gray-400 p-2">
                  {Array.from({ length: 10 }).map((_, i) => (
                    <div
                      key={i}
                      className={`w-full h-full rounded ${
                        i < filled ? 'bg-blue-500' : 'bg-gray-200'
                      }`}
                    ></div>
                  ))}
                </div>
              );
            })}
          </div>
        </div>
      );
    }

    return <div className="mb-4">{assessment.vraag}</div>;
  };

  return (
    <div className="max-w-2xl mx-auto p-6">
      <div className="bg-white rounded-lg shadow-lg p-8">
        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold mb-2">Getalbegrip Assessment</h2>
          <p className="text-gray-600">{assessment.instructie}</p>
        </div>

        {renderVisualization()}

        <div className="mb-6">
          <input
            type="number"
            value={answer}
            onChange={(e) => setAnswer(e.target.value)}
            onKeyPress={(e) => e.key === 'Enter' && handleSubmit()}
            autoFocus
            className="w-full text-4xl text-center border-2 border-gray-300 rounded-lg p-4 focus:border-blue-500 focus:outline-none"
            placeholder="?"
          />
        </div>

        <button
          onClick={handleSubmit}
          disabled={!answer}
          className="w-full bg-blue-600 text-white text-xl py-4 rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed"
        >
          Beantwoorden
        </button>
      </div>
    </div>
  );
}
