import axios from 'axios';
import type { 
  Student, Exercise, ExerciseResult, ExerciseSessionRequest, ExerciseAnswer, RekenmuurVisualization
} from '../types';

// Direct connection to backend
const api = axios.create({
  baseURL: 'http://localhost:8000/api',
  headers: {
    'Content-Type': 'application/json',
  },
});

// Students API
export const studentsApi = {
  getAll: () => api.get<Student[]>('/students'),
  getById: (id: number) => api.get<Student>(`/students/${id}`),
  create: (data: Omit<Student, 'id' | 'aangemaakt_op' | 'bijgewerkt_op'>) => 
    api.post<Student>('/students', data),
  update: (id: number, data: Partial<Student>) => 
    api.put<Student>(`/students/${id}`, data),
  delete: (id: number) => api.delete(`/students/${id}`),
};

// Exercises API
export const exercisesApi = {
  createSession: (data: ExerciseSessionRequest) => 
    api.post<Exercise[]>('/exercises/session', data),
  getExercise: (id: number) => api.get<Exercise>(`/exercises/${id}`),
  submitAnswer: (exerciseId: number, answer: ExerciseAnswer) => 
    api.post<ExerciseResult>(`/exercises/${exerciseId}/answer`, answer),
  getStudentResults: (studentId: number) => 
    api.get<ExerciseResult[]>(`/exercises/student/${studentId}/results`),
};

// Teacher Dashboard API
export const teacherDashboardApi = {
  getHelpNeeded: (classId: number) => 
    api.get(`/teacher/class/${classId}/help-needed`),
  getProgressStatus: (classId: number) => 
    api.get(`/teacher/class/${classId}/progress-status`),
  getWeekProgress: (classId: number) => 
    api.get(`/teacher/class/${classId}/week-progress`),
  getLongTermTrends: (classId: number) => 
    api.get(`/teacher/class/${classId}/long-term-trends`),
  getSuggestedInterventions: (studentId: number) => 
    api.get(`/teacher/student/${studentId}/interventions`),
  getDifferentiationGroups: (classId: number) => 
    api.get(`/teacher/class/${classId}/differentiation-groups`),
};

// Rekenmuur API
export const rekenmuurApi = {
  getStudentRekenmuur: (studentId: number) => 
    api.get<RekenmuurVisualization>(`/rekenmuur/student/${studentId}`),
  getClassRekenmuur: (classId: number) => 
    api.get(`/rekenmuur/class/${classId}`),
};

// Number Sense API
export const numberSenseApi = {
  createAssessment: (studentId: number, assessmentType: string, templateId?: number) =>
    api.post(`/number-sense/assess?leerling_id=${studentId}&assessment_type=${assessmentType}${templateId ? `&oefening_template_id=${templateId}` : ''}`),
  submitAssessment: (studentId: number, assessmentData: any, gegevenAntwoord: number, templateId?: number) =>
    api.post(`/number-sense/submit?leerling_id=${studentId}&gegeven_antwoord=${gegevenAntwoord}${templateId ? `&oefening_template_id=${templateId}` : ''}`, { assessment_data: assessmentData }),
  getStudentScores: (studentId: number, limit?: number) =>
    api.get(`/number-sense/student/${studentId}${limit ? `?limit=${limit}` : ''}`),
  getAverageScore: (studentId: number, days?: number) =>
    api.get(`/number-sense/student/${studentId}/average${days ? `?days=${days}` : ''}`),
};

// Retention API
export const retentionApi = {
  getMaintenanceNeeded: (studentId: number) =>
    api.get(`/retention/student/${studentId}/maintenance-needed`),
  getMaintenanceSession: (studentId: number, aantalOefeningen?: number) =>
    api.get(`/retention/student/${studentId}/maintenance-session${aantalOefeningen ? `?aantal_oefeningen=${aantalOefeningen}` : ''}`),
  getRetentionRisk: (studentId: number) =>
    api.get(`/retention/student/${studentId}/risk`),
  getMaintenanceSchedule: (studentId: number) =>
    api.get(`/retention/student/${studentId}/schedule`),
  updateRetention: (studentId: number, templateId: number) =>
    api.post(`/retention/student/${studentId}/template/${templateId}/update`),
};

// Motivation API
export const motivationApi = {
  getStudentSummary: (studentId: number) =>
    api.get(`/motivation/student/${studentId}/summary`),
  getClassChallenge: (classId: number) =>
    api.get(`/motivation/class/${classId}/challenge`),
  getStudentDiplomas: (studentId: number) =>
    api.get(`/motivation/student/${studentId}/diplomas`),
  checkDiplomaEligibility: (studentId: number) =>
    api.get(`/motivation/student/${studentId}/diplomas/check`),
  getStudentMessages: (studentId: number) =>
    api.get(`/motivation/student/${studentId}/messages`),
  markMessageRead: (studentId: number, messageId: number) =>
    api.post(`/motivation/student/${studentId}/messages/${messageId}/read`),
};

// Parent API
export const parentApi = {
  getDashboard: (parentId: number) =>
    api.get(`/parents/${parentId}/dashboard`),
  getChildProgress: (parentId: number, childId: number) =>
    api.get(`/parents/${parentId}/child/${childId}/progress`),
  getTipsForHome: (parentId: number, childId: number) =>
    api.get(`/parents/${parentId}/child/${childId}/tips`),
  submitFeedback: (parentId: number, childId: number, feedback: string, feedbackType?: string) =>
    api.post(`/parents/${parentId}/child/${childId}/feedback`, {
      feedback,
      feedback_type: feedbackType || "algemeen"
    }),
  getNotifications: (parentId: number, limit?: number) =>
    api.get(`/parents/${parentId}/notifications${limit ? `?limit=${limit}` : ''}`),
  markNotificationRead: (parentId: number, notificationId: number) =>
    api.post(`/parents/${parentId}/notifications/${notificationId}/read`),
};

// ML Diagnostics API
export const mlDiagnosticsApi = {
  analyzeStudent: (studentId: number) =>
    api.post(`/ml-diagnostics/student/${studentId}/analyze`),
  getPredictions: (studentId: number, unverifiedOnly?: boolean) =>
    api.get(`/ml-diagnostics/student/${studentId}/predictions${unverifiedOnly ? '?unverified_only=true' : ''}`),
  verifyPrediction: (predictionId: number, isJuist: boolean, opmerking?: string) =>
    api.post(`/ml-diagnostics/predictions/${predictionId}/verify`, {
      is_juist: isJuist,
      opmerking: opmerking
    }),
};

// Reports API
export const reportsApi = {
  generateParentReport: (studentId: number) =>
    api.get(`/reports/parent/${studentId}`),
  generateTeacherTransferReport: (studentId: number) =>
    api.get(`/reports/teacher-transfer/${studentId}`),
  generateRemedialSupportReport: (studentId: number) =>
    api.get(`/reports/remedial-support/${studentId}`),
};

// Transfer API
export const transferApi = {
  transferStudent: (studentId: number, newClassId: number, transferReason?: string) =>
    api.post(`/transfer/student/${studentId}/to-class/${newClassId}?transfer_reason=${transferReason || 'groepsovergang'}`),
  bulkTransferStudents: (studentIds: number[], newClassId: number, transferReason?: string) =>
    api.post('/transfer/bulk', {
      student_ids: studentIds,
      new_class_id: newClassId,
      transfer_reason: transferReason || 'groepsovergang'
    }),
  generateTransferEvaluation: (studentId: number) =>
    api.get(`/transfer/student/${studentId}/evaluation`),
  exportStudentData: (studentId: number) =>
    api.get(`/transfer/student/${studentId}/export`),
};
