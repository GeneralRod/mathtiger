import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom';
import StudentExercise from './components/StudentExercise/StudentExercise';
import TeacherDashboard from './components/TeacherDashboard/TeacherDashboard';
import Rekenmuur from './components/Rekenmuur/Rekenmuur';
import ParentDashboard from './components/ParentDashboard/ParentDashboard';
import RetentionSession from './components/Retention/RetentionSession';
import MLInsights from './components/MLDiagnostics/MLInsights';
import ReportGenerator from './components/Reports/ReportGenerator';

function App() {
  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        <nav className="bg-white shadow-sm border-b">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16">
              <div className="flex">
                <div className="flex-shrink-0 flex items-center">
                  <h1 className="text-xl font-bold text-gray-900">Rekenautomatisering Platform</h1>
                </div>
                <div className="hidden sm:ml-6 sm:flex sm:space-x-8">
                  <Link
                    to="/student-exercise"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Oefenen
                  </Link>
                  <Link
                    to="/teacher-dashboard"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Leerkracht Dashboard
                  </Link>
                  <Link
                    to="/rekenmuur"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Rekenmuur
                  </Link>
                  <Link
                    to="/retention"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Onderhoud
                  </Link>
                  <Link
                    to="/parent-dashboard"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Ouder Dashboard
                  </Link>
                  <Link
                    to="/ml-insights"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    ML Insights
                  </Link>
                  <Link
                    to="/reports"
                    className="border-transparent text-gray-500 hover:border-gray-300 hover:text-gray-700 inline-flex items-center px-1 pt-1 border-b-2 text-sm font-medium"
                  >
                    Rapporten
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </nav>

        <main className="max-w-7xl mx-auto py-6 sm:px-6 lg:px-8">
          <Routes>
            <Route path="/" element={<StudentExercise studentId={1} />} />
            <Route path="/student-exercise" element={<StudentExercise studentId={1} />} />
            <Route path="/teacher-dashboard" element={<TeacherDashboard classId={1} />} />
            <Route path="/rekenmuur" element={<Rekenmuur studentId={1} />} />
            <Route path="/retention" element={<RetentionSession studentId={1} />} />
            <Route path="/parent-dashboard" element={<ParentDashboard parentId={1} />} />
            <Route path="/ml-insights" element={<MLInsights studentId={1} />} />
            <Route path="/reports" element={<ReportGenerator studentId={1} />} />
          </Routes>
        </main>
      </div>
    </Router>
  );
}

export default App;
