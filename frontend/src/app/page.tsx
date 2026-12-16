
"use client";

import { useCallback, useEffect, useState } from "react";
import Image from "next/image";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { siPython, siCplusplus } from "simple-icons";
import {
  LayoutDashboard,
  BookOpen,
  BrainCircuit,
  ClipboardList,
  Settings,
  Bell,
  Search,
  ChevronRight,
  Clock3,
  GraduationCap,
  Menu,
  X,
  Play,
  Send,
  Loader2,
  CheckCircle2,
  AlertCircle,
  Code2,
  RotateCcw,
  FileText,
  Timer,
  MessageSquare,
  Bot,
  User,
  Plus,
  Trash2,
  Pencil,
  Flame,
  Target,
  Trophy,
  TrendingUp,
  CalendarDays,
} from "lucide-react";

const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL || "http://127.0.0.1:8000";

type Subject = "python" | "cpp" | "dsa";

type Source = {
  id?: string;
  source_id?: string;
  file?: string;
  source?: string;
  page?: string | number;
  topic?: string;
};

type ExamQuestion = {
  id: number | string;
  type: string;
  question: string;
  code?: string;
  options?: Record<string, string> | string[];
  correct_answer?: string;
  explanation?: string;
  marks?: number;
};

type Exam = {
  title: string;
  subject: string;
  questions: ExamQuestion[];
};

type GradeResult = {
  earned_marks: number;
  total_marks: number;
  percentage: number;
  results: {
    question_id: number | string;
    question: string;
    submitted_answer: string;
    correct_answer: string;
    correct: boolean;
    marks_awarded: number;
    total_marks: number;
    explanation: string;
    feedback?: string[];
    partial_credit?: boolean;
    option_explanations?: Record<string, string>;
  }[];
};

type ProgressSummary = {
  learning_count: number;
  exam_count: number;
  average_score: number | null;
  total_activities: number;
  by_subject: Record<string, {
    learning_count: number;
    exam_count: number;
    average_score: number | null;
  }>;
  recent: {
    id: number;
    activity_type: string;
    subject: string;
    title: string;
    detail: string;
    earned_marks: number | null;
    total_marks: number | null;
    percentage: number | null;
    created_at: string;
  }[];
};

type AnalyticsSummary = {
  timezone: string;
  streak_days: number;
  active_days_total: number;
  weekly_activity: { date: string; label: string; learning: number; exams: number; total: number }[];
  weekly_learning: number;
  weekly_exams: number;
  today_learning: number;
  goals: { daily_learning_target: number; weekly_learning_target: number; weekly_exam_target: number };
  goal_progress: { daily_learning_percent: number; weekly_learning_percent: number; weekly_exam_percent: number };
  courses: { subject: Subject; learning_count: number; exam_count: number; total_activity: number }[];
  score_trend: { date: string; score: number; topic: string; subject: string }[];
  achievements: { id: string; title: string; description: string; earned: boolean }[];
  totals: { learning: number; exams: number; activities: number };
};

type ChatMessage = {
  role: "user" | "assistant";
  content: string;
  sources?: Source[];
  toolTrace?: {
    tool: string;
    status: string;
    summary: string;
  }[];
};

type AgentConversation = {
  id: number;
  title: string;
  subject: Subject;
  created_at: string;
  updated_at: string;
  message_count?: number;
};

const courses = [
  {
    name: "Python Programming",
    description: "Learn programming fundamentals and problem solving.",
    color: "python",
    subject: "python" as Subject,
  },
  {
    name: "C++ Programming",
    description: "Master programming fundamentals and object-oriented concepts.",
    color: "cpp",
    subject: "cpp" as Subject,
  },
  {
    name: "Data Structures & Algorithms",
    description: "Build algorithmic thinking and problem-solving skills.",
    color: "dsa",
    subject: "dsa" as Subject,
  },
];

function SubjectLogo({ subject }: { subject: Subject }) {
  if (subject === "python" || subject === "cpp") {
    const logo = subject === "python" ? siPython : siCplusplus;
    return (
      <svg viewBox="0 0 24 24" role="img" aria-label={subject === "python" ? "Python logo" : "C plus plus logo"}>
        <path d={logo.path} fill="currentColor" />
      </svg>
    );
  }

  return (
    <svg viewBox="0 0 64 64" role="img" aria-label="Data structures and algorithms network logo">
      <g fill="none" stroke="currentColor" strokeWidth="4" strokeLinecap="round" strokeLinejoin="round">
        <path d="M32 15v13M32 28L14 45M32 28l18 17" />
        <circle cx="32" cy="11" r="7" fill="currentColor" />
        <circle cx="12" cy="49" r="7" fill="currentColor" />
        <circle cx="52" cy="49" r="7" fill="currentColor" />
        <circle cx="32" cy="32" r="5" fill="currentColor" />
      </g>
    </svg>
  );
}

const navigation = [
  { name: "Dashboard", icon: LayoutDashboard },
  { name: "Learning Mode", icon: BookOpen },
  { name: "Examination", icon: ClipboardList },
  { name: "AI Agent", icon: BrainCircuit },
];

const subjectLabels: Record<Subject, string> = {
  python: "Python Programming",
  cpp: "C++ Programming",
  dsa: "Data Structures & Algorithms",
};

async function apiRequest(endpoint: string, payload?: unknown) {
  const method = payload && typeof payload === "object" && "__method" in payload
    ? String((payload as { __method: string }).__method)
    : payload ? "POST" : "GET";
  const body = payload && typeof payload === "object" && "__method" in payload
    ? undefined
    : payload;
  const response = await fetch(`${API_BASE}${endpoint}`, {
    method,
    headers: { "Content-Type": "application/json" },
    ...(body ? { body: JSON.stringify(body) } : {}),
  });

  const data = await response.json().catch(() => ({}));

  if (!response.ok) {
    throw new Error(
      data.detail || data.message || `Request failed (${response.status})`
    );
  }

  return data;
}

function getOptions(question: ExamQuestion): [string, string][] {
  const options = question.options;

  if (Array.isArray(options)) {
    return options.map((value, index) => [
      String.fromCharCode(65 + index),
      String(value),
    ]);
  }

  if (options && typeof options === "object") {
    return Object.entries(options);
  }

  return [];
}

function formatTime(seconds: number) {
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = seconds % 60;

  return `${String(minutes).padStart(2, "0")}:${String(
    remainingSeconds
  ).padStart(2, "0")}`;
}

export default function Home() {
  const [activePage, setActivePage] = useState("Dashboard");
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [searchQuery, setSearchQuery] = useState("");
  const [searchOpen, setSearchOpen] = useState(false);
  const [progress, setProgress] = useState<ProgressSummary | null>(null);
  const [progressLoading, setProgressLoading] = useState(true);
  const [progressError, setProgressError] = useState("");
  const [analytics, setAnalytics] = useState<AnalyticsSummary | null>(null);
  const [analyticsLoading, setAnalyticsLoading] = useState(true);
  const [goalsSaving, setGoalsSaving] = useState(false);
  const [goalDraft, setGoalDraft] = useState({ daily_learning_target: 3, weekly_learning_target: 15, weekly_exam_target: 3 });
  const [analyticsError, setAnalyticsError] = useState("");

  // Learning Mode
  const [learningSubject, setLearningSubject] = useState<Subject>("python");
  const [learningQuestion, setLearningQuestion] = useState("");
  const [learningAnswer, setLearningAnswer] = useState("");
  const [learningSources, setLearningSources] = useState<Source[]>([]);
  const [learningModel, setLearningModel] = useState("");
  const [learningLoading, setLearningLoading] = useState(false);
  const [learningError, setLearningError] = useState("");

  // Examination
  const [examSubject, setExamSubject] = useState<Subject>("dsa");
  const [examTopic, setExamTopic] = useState("");
  const [examCount, setExamCount] = useState(10);
  const [examType, setExamType] = useState("mixed");
  const [examDuration, setExamDuration] = useState(30);
  const [exam, setExam] = useState<Exam | null>(null);
  const [examSources, setExamSources] = useState<Source[]>([]);
  const [examAnswers, setExamAnswers] = useState<Record<string, string>>({});
  const [examLoading, setExamLoading] = useState(false);
  const [examGrading, setExamGrading] = useState(false);
  const [examError, setExamError] = useState("");
  const [gradeResult, setGradeResult] = useState<GradeResult | null>(null);
  const [timeLeft, setTimeLeft] = useState(0);
  const [deadline, setDeadline] = useState<number | null>(null);

  // AI Agent
  const [agentSubject, setAgentSubject] = useState<Subject>("dsa");
  const [agentInput, setAgentInput] = useState("");
  const [agentMessages, setAgentMessages] = useState<ChatMessage[]>([]);
  const [agentLoading, setAgentLoading] = useState(false);
  const [agentError, setAgentError] = useState("");
  const [agentConversationId, setAgentConversationId] = useState<number | null>(null);
  const [agentConversations, setAgentConversations] = useState<AgentConversation[]>([]);
  const [agentHistorySearch, setAgentHistorySearch] = useState("");
  const [agentHistoryLoading, setAgentHistoryLoading] = useState(false);

  const refreshAgentHistory = useCallback(async (search = "") => {
    setAgentHistoryLoading(true);
    try {
      const data = await apiRequest(`/api/agent/conversations?search=${encodeURIComponent(search)}`);
      setAgentConversations(data.conversations || []);
    } catch (error) {
      console.error("Could not load AI Agent history:", error);
    } finally {
      setAgentHistoryLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshAgentHistory("");
  }, [refreshAgentHistory]);

  const startNewAgentConversation = async () => {
    try {
      const data = await apiRequest("/api/agent/conversations", { subject: agentSubject });
      const conversation = data.conversation as AgentConversation;
      setAgentConversationId(conversation.id);
      setAgentSubject(conversation.subject);
      setAgentMessages([]);
      setAgentError("");
      await refreshAgentHistory();
    } catch (error) {
      setAgentError(error instanceof Error ? error.message : "Could not start a new conversation.");
    }
  };

  const openAgentConversation = async (id: number) => {
    try {
      const data = await apiRequest(`/api/agent/conversations/${id}`);
      const conversation = data.conversation;
      setAgentConversationId(conversation.id);
      setAgentSubject(conversation.subject);
      setAgentMessages((conversation.messages || []).map((message: any) => ({
        role: message.role,
        content: message.content,
        toolTrace: message.tool_trace || [],
      })));
      setAgentError("");
    } catch (error) {
      setAgentError(error instanceof Error ? error.message : "Could not open this conversation.");
    }
  };

  const removeAgentConversation = async (id: number) => {
    if (!window.confirm("Delete this conversation permanently?")) return;
    try {
      await apiRequest(`/api/agent/conversations/${id}`, { __method: "DELETE" });
      if (agentConversationId === id) {
        setAgentConversationId(null);
        setAgentMessages([]);
      }
      await refreshAgentHistory();
    } catch (error) {
      setAgentError(error instanceof Error ? error.message : "Could not delete conversation.");
    }
  };

  const renameAgentConversation = async (conversation: AgentConversation) => {
    const title = window.prompt("Rename conversation:", conversation.title);
    if (!title?.trim()) return;
    try {
      await fetch(`${API_BASE}/api/agent/conversations/${conversation.id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ title: title.trim() }),
      }).then(async (response) => {
        if (!response.ok) throw new Error("Could not rename conversation.");
      });
      await refreshAgentHistory();
    } catch (error) {
      setAgentError(error instanceof Error ? error.message : "Could not rename conversation.");
    }
  };

  const selectPage = (page: string) => {
    setActivePage(page);
    setSidebarOpen(false);
  };

  const refreshProgress = useCallback(async () => {
    try {
      const data = await apiRequest("/api/progress/summary");
      setProgress(data.progress || null);
      setProgressError("");
    } catch (error) {
      setProgressError(
        error instanceof Error ? error.message : "Progress is unavailable."
      );
    } finally {
      setProgressLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshProgress();
  }, [refreshProgress]);

  const refreshAnalytics = useCallback(async () => {
    try {
      const data = await apiRequest("/api/analytics/summary");
      const value = data.analytics as AnalyticsSummary;
      setAnalytics(value || null);
      if (value?.goals) setGoalDraft(value.goals);
      setAnalyticsError("");
    } catch (error) {
      setAnalyticsError(error instanceof Error ? error.message : "Analytics are unavailable.");
    } finally {
      setAnalyticsLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshAnalytics();
  }, [refreshAnalytics]);

  const saveStudyGoals = async () => {
    setGoalsSaving(true);
    try {
      await apiRequest("/api/analytics/goals", { ...goalDraft, __method: "PUT" });
      await refreshAnalytics();
    } catch (error) {
      setAnalyticsError(error instanceof Error ? error.message : "Could not save study goals.");
    } finally {
      setGoalsSaving(false);
    }
  };

  // ------------------------------------------
  // LEARNING MODE
  // ------------------------------------------

  const askLearning = async () => {
    if (learningQuestion.trim().length < 3) {
      setLearningError("Please enter a question with at least 3 characters.");
      return;
    }

    setLearningLoading(true);
    setLearningError("");
    setLearningAnswer("");
    setLearningSources([]);
    setLearningModel("");

    try {
      const data = await apiRequest("/api/learning/ask", {
        question: learningQuestion.trim(),
        subject: learningSubject,
        top_k: 5,
      });

      setLearningAnswer(data.result?.answer || "No answer was returned.");
      setLearningSources(data.result?.sources || []);
      setLearningModel(data.result?.model || "");
      // Save the completed learning interaction to the local SQLite progress database.
      try {
        await apiRequest("/api/progress/learning", {
          subject: learningSubject,
          question: learningQuestion.trim(),
          answer: data.result?.answer || "",
        });
        await refreshProgress();
        await refreshAnalytics();
      } catch (progressSaveError) {
        console.error("Learning activity could not be saved:", progressSaveError);
      }
    } catch (error) {
      setLearningError(
        error instanceof Error ? error.message : "Unable to contact the AI."
      );
    } finally {
      setLearningLoading(false);
    }
  };

  // ------------------------------------------
  // EXAMINATION MODE
  // ------------------------------------------

  const generateExam = async () => {
    if (examTopic.trim().length < 2) {
      setExamError("Please enter an examination topic.");
      return;
    }

    setExamLoading(true);
    setExamError("");
    setGradeResult(null);
    setExam(null);
    setExamAnswers({});
    setDeadline(null);

    try {
      const data = await apiRequest("/api/exams/generate", {
        subject: examSubject,
        topic: examTopic.trim(),
        count: examCount,
        question_type: examType,
        top_k: 5,
      });

      // The existing FastAPI endpoint returns:
      // data.exam.exam = normalized examination object.
      const generatedExam = data.exam?.exam;

      if (!generatedExam || !Array.isArray(generatedExam.questions)) {
        throw new Error("The backend returned an unexpected exam format.");
      }

      setExam(generatedExam);
      setExamSources(data.exam?.sources || []);
      setExamAnswers({});

      const seconds = examDuration * 60;
      setTimeLeft(seconds);
      setDeadline(Date.now() + seconds * 1000);
    } catch (error) {
      setExamError(
        error instanceof Error ? error.message : "Exam generation failed."
      );
    } finally {
      setExamLoading(false);
    }
  };

  const submitExam = useCallback(
    async (automatic = false) => {
      if (!exam || examGrading || gradeResult) return;

      if (
        !automatic &&
        !window.confirm(
          "Are you sure you want to submit your examination?"
        )
      ) {
        return;
      }

      setExamGrading(true);
      setExamError("");

      try {
        const data = await apiRequest("/api/exams/grade", {
          exam,
          answers: examAnswers,
        });

        setGradeResult(data.result);
        setDeadline(null);
        setTimeLeft(0);

        // Persist only a successfully graded examination.
        try {
          await apiRequest("/api/progress/exams", {
            subject: exam.subject || examSubject,
            topic: exam.title || examTopic || "Practice examination",
            earned_marks: Number(data.result?.earned_marks || 0),
            total_marks: Number(data.result?.total_marks || 0),
            percentage: Number(data.result?.percentage || 0),
          });
          await refreshProgress();
          await refreshAnalytics();
        } catch (progressSaveError) {
          console.error("Exam result could not be saved:", progressSaveError);
        }
      } catch (error) {
        setExamError(
          error instanceof Error ? error.message : "Exam submission failed."
        );
      } finally {
        setExamGrading(false);
      }
    },
    [exam, examAnswers, examGrading, gradeResult]
  );

  // The countdown uses an absolute deadline so that ordinary rerenders
  // do not restart the examination timer.
  useEffect(() => {
    if (!exam || !deadline || gradeResult) return;

    const interval = window.setInterval(() => {
      const remaining = Math.max(
        0,
        Math.ceil((deadline - Date.now()) / 1000)
      );

      setTimeLeft(remaining);

      if (remaining === 0) {
        window.clearInterval(interval);
        void submitExam(true);
      }
    }, 500);

    return () => window.clearInterval(interval);
  }, [exam, deadline, gradeResult, submitExam]);

  const updateExamAnswer = (questionId: string | number, value: string) => {
    setExamAnswers((previous) => ({
      ...previous,
      [String(questionId)]: value,
    }));
  };

  const resetExam = () => {
    setExam(null);
    setGradeResult(null);
    setExamAnswers({});
    setExamSources([]);
    setDeadline(null);
    setTimeLeft(0);
    setExamError("");
  };

  // ------------------------------------------
  // AI AGENT
  // ------------------------------------------

  const sendAgentMessage = async () => {
    const message = agentInput.trim();

    if (!message || agentLoading) return;

    const previousMessages = agentMessages;

    setAgentInput("");
    setAgentError("");
    setAgentMessages((previous) => [
      ...previous,
      { role: "user", content: message },
    ]);
    setAgentLoading(true);

    try {
      const history = previousMessages.map((item) => ({
        role: item.role,
        content: item.content,
      }));

      const data = await apiRequest("/api/agent/chat", {
        message,
        subject: agentSubject,
        conversation_history: history,
        conversation_id: agentConversationId,
      });

      const result = data.result;
      if (data.conversation_id) setAgentConversationId(data.conversation_id);

      setAgentMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: result?.answer || "The agent returned no answer.",
          toolTrace: result?.tool_trace || [],
        },
      ]);
      await refreshAgentHistory();
    } catch (error) {
      setAgentError(
        error instanceof Error ? error.message : "The AI Agent is unavailable."
      );
    } finally {
      setAgentLoading(false);
    }
  };

  const clearAgentConversation = () => {
    void startNewAgentConversation();
  };

  // ------------------------------------------
  // DASHBOARD
  // ------------------------------------------

  const renderDashboard = () => (
    <div className="dashboard-content">
      <section className="welcome-banner">
        <div className="welcome-image">
          <Image
            src="/images/graduate-welcome.jpg"
            alt="ASTU graduate"
            fill
            priority
            sizes="(max-width: 768px) 100vw, 45vw"
            className="graduate-image"
          />
        </div>

        <div className="welcome-text">
          <h2>
            Welcome Back,
            <br />
            <span>Student!</span>
          </h2>
          <p>Continue your coding journey with ASTU CodeMentor.</p>
          <button
            className="welcome-button"
            onClick={() => selectPage("Learning Mode")}
          >
            Resume Learning <ChevronRight size={18} />
          </button>
        </div>

        <div className="welcome-decoration decoration-one" />
        <div className="welcome-decoration decoration-two" />
      </section>

      <section className="section-heading">
        <div>
          <h2>Your Learning Overview</h2>
          <p>Your learning workspace at a glance.</p>
        </div>
      </section>

      <section className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon stat-blue"><BookOpen size={22} /></div>
          <div>
            <span>Learning Questions</span>
            <h3>{progressLoading ? "…" : progress?.learning_count ?? 0}</h3>
            <small>Saved learning interactions</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon stat-green"><ClipboardList size={22} /></div>
          <div>
            <span>Completed Exams</span>
            <h3>{progressLoading ? "…" : progress?.exam_count ?? 0}</h3>
            <small>Graded practice examinations</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon stat-purple"><GraduationCap size={22} /></div>
          <div>
            <span>Average Exam Score</span>
            <h3>{progress?.average_score == null ? "—" : `${progress.average_score}%`}</h3>
            <small>{progress?.exam_count ? "Across saved exam results" : "Complete an exam to begin"}</small>
          </div>
        </div>

        <div className="stat-card">
          <div className="stat-icon stat-orange"><Clock3 size={22} /></div>
          <div>
            <span>Total Activities</span>
            <h3>{progressLoading ? "…" : progress?.total_activities ?? 0}</h3>
            <small>Learning and exam records</small>
          </div>
        </div>
      </section>

      <section className="analytics-section">
        <div className="section-heading analytics-heading">
          <div>
            <h2>Student Analytics</h2>
            <p>Your activity, consistency, goals and achievements from saved records.</p>
          </div>
          <button className="view-all-button" onClick={() => { void refreshProgress(); void refreshAnalytics(); }}>
            Refresh analytics <RotateCcw size={15} />
          </button>
        </div>
        {analyticsError && <p className="analytics-error">Analytics: {analyticsError}</p>}
        <div className="analytics-top-grid">
          <article className="analytics-highlight-card streak-card">
            <div className="analytics-highlight-icon"><Flame size={22} /></div>
            <div><span>Current study streak</span><strong>{analyticsLoading ? "…" : analytics?.streak_days ?? 0} days</strong><small>Consecutive active days · UTC</small></div>
          </article>
          <article className="analytics-highlight-card">
            <div className="analytics-highlight-icon"><CalendarDays size={22} /></div>
            <div><span>Active study days</span><strong>{analyticsLoading ? "…" : analytics?.active_days_total ?? 0}</strong><small>Days with a saved learning or exam activity</small></div>
          </article>
          <article className="analytics-highlight-card">
            <div className="analytics-highlight-icon"><TrendingUp size={22} /></div>
            <div><span>This week</span><strong>{analyticsLoading ? "…" : (analytics?.weekly_learning ?? 0) + (analytics?.weekly_exams ?? 0)}</strong><small>{analytics?.weekly_learning ?? 0} learning · {analytics?.weekly_exams ?? 0} exams</small></div>
          </article>
        </div>

        <div className="analytics-main-grid">
          <article className="analytics-panel weekly-panel">
            <div className="analytics-panel-title"><div><h3>Weekly Activity</h3><p>Last 7 days · saved interactions</p></div><span className="analytics-legend"><i className="legend-learning" /> Learning <i className="legend-exam" /> Exams</span></div>
            <div className="weekly-chart" role="img" aria-label="Weekly learning and examination activity chart">
              {(analytics?.weekly_activity || []).map((day) => {
                const max = Math.max(1, ...(analytics?.weekly_activity || []).map((d) => d.total));
                return <div className="weekly-chart-day" key={day.date}>
                  <div className="weekly-chart-bars"><span className="weekly-bar-learning" style={{ height: `${day.learning / max * 100}%` }} title={`${day.learning} learning`} /><span className="weekly-bar-exam" style={{ height: `${day.exams / max * 100}%` }} title={`${day.exams} exams`} /></div>
                  <strong>{day.total}</strong><small>{day.label}</small>
                </div>;
              })}
              {analyticsLoading && <p className="analytics-empty">Loading weekly activity…</p>}
            </div>
            {!analyticsLoading && !(analytics?.totals.activities) && <p className="analytics-empty">Your weekly chart will appear after your first learning question or completed exam.</p>}
          </article>

          <article className="analytics-panel goals-panel">
            <div className="analytics-panel-title"><div><h3><Target size={18} /> Study Goals</h3><p>Adjust your personal targets</p></div></div>
            <div className="goal-progress-row"><div><span>Daily learning questions</span><strong>{analytics?.today_learning ?? 0}/{analytics?.goals.daily_learning_target ?? goalDraft.daily_learning_target}</strong></div><div className="goal-track"><i style={{ width: `${analytics?.goal_progress.daily_learning_percent ?? 0}%` }} /></div></div>
            <div className="goal-progress-row"><div><span>Weekly learning questions</span><strong>{analytics?.weekly_learning ?? 0}/{analytics?.goals.weekly_learning_target ?? goalDraft.weekly_learning_target}</strong></div><div className="goal-track"><i style={{ width: `${analytics?.goal_progress.weekly_learning_percent ?? 0}%` }} /></div></div>
            <div className="goal-progress-row"><div><span>Weekly completed exams</span><strong>{analytics?.weekly_exams ?? 0}/{analytics?.goals.weekly_exam_target ?? goalDraft.weekly_exam_target}</strong></div><div className="goal-track"><i style={{ width: `${analytics?.goal_progress.weekly_exam_percent ?? 0}%` }} /></div></div>
            <div className="goal-edit-grid">
              <label>Daily questions<input type="number" min="1" max="50" value={goalDraft.daily_learning_target} onChange={(e) => setGoalDraft({ ...goalDraft, daily_learning_target: Number(e.target.value) })} /></label>
              <label>Weekly questions<input type="number" min="1" max="250" value={goalDraft.weekly_learning_target} onChange={(e) => setGoalDraft({ ...goalDraft, weekly_learning_target: Number(e.target.value) })} /></label>
              <label>Weekly exams<input type="number" min="1" max="30" value={goalDraft.weekly_exam_target} onChange={(e) => setGoalDraft({ ...goalDraft, weekly_exam_target: Number(e.target.value) })} /></label>
            </div>
            <button className="goal-save-button" disabled={goalsSaving} onClick={() => void saveStudyGoals()}>{goalsSaving ? "Saving…" : "Save study goals"}</button>
          </article>
        </div>

        <div className="analytics-bottom-grid">
          <article className="analytics-panel course-analytics-panel">
            <div className="analytics-panel-title"><div><h3>Course Activity</h3><p>Activity counts by subject · not a mastery score</p></div></div>
            {(analytics?.courses || []).map((course) => <div className="course-analytics-row" key={course.subject}>
              <span className={`course-icon ${course.subject}`}><SubjectLogo subject={course.subject} /></span>
              <div className="course-analytics-copy"><strong>{subjectLabels[course.subject]}</strong><small>{course.learning_count} learning · {course.exam_count} exams</small><div className="goal-track"><i style={{ width: `${Math.min(100, course.total_activity / Math.max(1, ...(analytics?.courses || []).map((c) => c.total_activity)) * 100)}%` }} /></div></div>
              <b>{course.total_activity}</b>
            </div>)}
          </article>
          <article className="analytics-panel score-analytics-panel">
            <div className="analytics-panel-title"><div><h3>Exam Performance</h3><p>Most recent 10 completed exams</p></div></div>
            {!analytics?.score_trend.length ? <p className="analytics-empty">Complete an examination to see your score trend.</p> : <div className="score-trend-list">{analytics.score_trend.slice().reverse().map((item, index) => <div className="score-trend-item" key={`${item.date}-${index}`}><div><strong>{item.topic}</strong><small>{subjectLabels[item.subject as Subject] || item.subject} · {item.date}</small></div><div className="score-trend-value"><span className={item.score >= 70 ? "score-good" : "score-needs-work"}>{item.score}%</span><div className="score-trend-meter"><i style={{ width: `${item.score}%` }} /></div></div></div>)}</div>}
          </article>
        </div>

        <article className="analytics-panel achievements-panel">
          <div className="analytics-panel-title"><div><h3><Trophy size={18} /> Achievements</h3><p>Milestones unlock automatically from your saved activity.</p></div><span className="achievement-count">{analytics?.achievements.filter((item) => item.earned).length ?? 0}/{analytics?.achievements.length ?? 6} unlocked</span></div>
          <div className="achievements-grid">{(analytics?.achievements || []).map((achievement) => <div className={`achievement-card ${achievement.earned ? "earned" : "locked"}`} key={achievement.id}><span className="achievement-icon"><Trophy size={19} /></span><div><strong>{achievement.title}</strong><small>{achievement.description}</small></div><b>{achievement.earned ? "Unlocked" : "Locked"}</b></div>)}</div>
        </article>
      </section>

      <section className="progress-history-panel">
        <div className="section-heading">
          <div>
            <h2>Your Learning Progress</h2>
            <p>Activity saved on this computer and available after restarting.</p>
          </div>
          <button className="view-all-button" onClick={() => void refreshProgress()}>
            Refresh <RotateCcw size={15} />
          </button>
        </div>

        {progressError && <p className="progress-empty">Progress service: {progressError}</p>}

        <div className="subject-progress-grid">
          {(["python", "cpp", "dsa"] as Subject[]).map((subject) => {
            const item = progress?.by_subject?.[subject];
            const learningCount = item?.learning_count || 0;
            const examCount = item?.exam_count || 0;
            return (
              <article className="subject-progress-card" key={subject}>
                <div className="subject-progress-title">
                  <span className={`course-icon ${subject}`}><SubjectLogo subject={subject} /></span>
                  <strong>{subjectLabels[subject]}</strong>
                </div>
                <div className="subject-progress-numbers">
                  <span>{learningCount} learning</span>
                  <span>{examCount} exams</span>
                </div>
                <div className="progress-track">
                  <span style={{ width: `${Math.min(100, (learningCount + examCount) * 10)}%` }} />
                </div>
                <small>{item?.average_score == null ? "No exam score yet" : `Average exam score: ${item.average_score}%`}</small>
              </article>
            );
          })}
        </div>

        <div className="recent-activity">
          <h3>Recent Activity</h3>
          {progressLoading ? (
            <p className="progress-empty">Loading your saved activity…</p>
          ) : !progress?.recent?.length ? (
            <p className="progress-empty">No activity recorded yet. Ask a question in Learning Mode or complete an examination to start building your progress.</p>
          ) : (
            <div className="recent-activity-list">
              {progress.recent.slice(0, 6).map((activity) => (
                <div className="recent-activity-item" key={activity.id}>
                  <span className={`activity-type-icon ${activity.activity_type}`}>
                    {activity.activity_type === "exam" ? <ClipboardList size={17} /> : <BookOpen size={17} />}
                  </span>
                  <div className="recent-activity-copy">
                    <strong>{activity.title}</strong>
                    <small>{subjectLabels[activity.subject as Subject] || activity.subject} · {activity.activity_type === "exam" ? "Examination" : "Learning"} · {new Date(activity.created_at).toLocaleString()}</small>
                  </div>
                  {activity.activity_type === "exam" && (
                    <strong className="activity-score">{activity.percentage ?? 0}%</strong>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </section>

      <section className="section-heading courses-heading">
        <div>
          <h2>Your Courses</h2>
          <p>Choose a subject and continue building your skills.</p>
        </div>
        <button
          className="view-all-button"
          onClick={() => selectPage("Learning Mode")}
        >
          Open Learning <ChevronRight size={17} />
        </button>
      </section>

      <section className="courses-grid">
        {courses.map((course) => (
          <article className="course-card" key={course.name}>
            <div className="course-card-top">
              <div className={`course-icon ${course.color}`}>
                <SubjectLogo subject={course.subject} />
              </div>
              <span className="course-status">ASTU course</span>
            </div>

            <h3>{course.name}</h3>
            <p>{course.description}</p>

            <div className="course-card-bottom">
              <span>AI-powered course support</span>
              <button
                onClick={() => {
                  setLearningSubject(course.subject);
                  selectPage("Learning Mode");
                }}
              >
                <Play size={15} fill="currentColor" />
                Learn
              </button>
            </div>
          </article>
        ))}
      </section>

      <footer className="dashboard-footer">
        <span>ASTU CodeMentor AI</span>
        <span>Learn. Practice. Progress.</span>
      </footer>
    </div>
  );

  // ------------------------------------------
  // LEARNING MODE PAGE
  // ------------------------------------------

  const renderLearning = () => (
    <div className="workspace-page">
      <div className="workspace-heading">
        <div>
          <span className="eyebrow"><BookOpen size={15} /> AI LEARNING ASSISTANT</span>
          <h2>Learn with CodeMentor AI</h2>
          <p>
            Ask programming questions and receive explanations grounded in
            your ASTU course materials.
          </p>
        </div>
        <div className="workspace-heading-icon learning-heading-icon">
          <BrainCircuit size={30} />
        </div>
      </div>

      <section className="workspace-card learning-controls">
        <label className="field-label" htmlFor="learning-subject">Select subject</label>
        <select
          id="learning-subject"
          value={learningSubject}
          onChange={(event) => setLearningSubject(event.target.value as Subject)}
        >
          <option value="python">Python Programming</option>
          <option value="cpp">C++ Programming</option>
          <option value="dsa">Data Structures & Algorithms</option>
        </select>

        <label className="field-label" htmlFor="learning-question">
          What would you like to understand?
        </label>
        <textarea
          id="learning-question"
          className="large-textarea"
          value={learningQuestion}
          onChange={(event) => setLearningQuestion(event.target.value)}
          placeholder="For example: Explain binary search step by step with a worked example..."
          rows={5}
          maxLength={5000}
        />

        <div className="input-footer">
          <span>{learningQuestion.length}/5000 characters</span>
          <button
            className="primary-action"
            onClick={askLearning}
            disabled={learningLoading || learningQuestion.trim().length < 3}
          >
            {learningLoading ? (
              <><Loader2 className="spin" size={17} /> Thinking...</>
            ) : (
              <><Send size={17} /> Ask CodeMentor</>
            )}
          </button>
        </div>

        {learningError && (
          <div className="error-message"><AlertCircle size={17} /> {learningError}</div>
        )}
      </section>

      {learningLoading && (
        <div className="loading-panel">
          <Loader2 className="spin" size={27} />
          <strong>CodeMentor is preparing your explanation...</strong>
          <span>Searching relevant ASTU course materials and generating an answer.</span>
        </div>
      )}

      {learningAnswer && !learningLoading && (
        <section className="workspace-card answer-card">
          <div className="answer-heading">
            <div className="answer-icon"><Bot size={21} /></div>
            <div>
              <h3>CodeMentor's Explanation</h3>
              <span>{subjectLabels[learningSubject]}</span>
            </div>
            {learningModel && <span className="model-label">{learningModel}</span>}
          </div>

          <div className="answer-content markdown-content">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>{learningAnswer}</ReactMarkdown>
          </div>

          {learningSources.length > 0 && (
            <div className="sources-section">
              <h4><FileText size={17} /> Retrieved Course Sources</h4>
              <div className="source-list">
                {learningSources.map((source, index) => (
                  <div className="source-item" key={`${source.id || index}-${source.file}`}>
                    <strong>[{source.id || `S${index + 1}`}]</strong>
                    <div>
                      <span>{source.file || "Course material"}</span>
                      <small>
                        Page: {source.page ?? "Not available"} · Topic: {source.topic || "Not classified"}
                      </small>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </section>
      )}
    </div>
  );

  // ------------------------------------------
  // EXAMINATION PAGE
  // ------------------------------------------

  const renderExamination = () => (
    <div className="workspace-page">
      <div className="workspace-heading">
        <div>
          <span className="eyebrow"><ClipboardList size={15} /> EXAMINATION CENTER</span>
          <h2>Test Your Knowledge</h2>
          <p>Generate an examination from your selected ASTU subject.</p>
        </div>
        <div className="workspace-heading-icon exam-heading-icon">
          <ClipboardList size={30} />
        </div>
      </div>

      {!exam && (
        <section className="workspace-card exam-setup">
          <h3><Settings size={19} /> Examination Settings</h3>

          <div className="settings-grid">
            <div>
              <label className="field-label" htmlFor="exam-subject">Subject</label>
              <select
                id="exam-subject"
                value={examSubject}
                onChange={(event) => setExamSubject(event.target.value as Subject)}
              >
                <option value="python">Python Programming</option>
                <option value="cpp">C++ Programming</option>
                <option value="dsa">Data Structures & Algorithms</option>
              </select>
            </div>

            <div>
              <label className="field-label" htmlFor="exam-topic">Topic or chapter</label>
              <input
                id="exam-topic"
                value={examTopic}
                onChange={(event) => setExamTopic(event.target.value)}
                placeholder="e.g. Searching and Sorting"
                maxLength={500}
              />
            </div>

            <div>
              <label className="field-label" htmlFor="exam-count">Number of questions</label>
              <select
                id="exam-count"
                value={examCount}
                onChange={(event) => setExamCount(Number(event.target.value))}
              >
                {[5, 10, 15, 20, 25, 30].map((number) => (
                  <option key={number} value={number}>{number} questions</option>
                ))}
              </select>
            </div>

            <div>
              <label className="field-label" htmlFor="exam-type">Question type</label>
              <select
                id="exam-type"
                value={examType}
                onChange={(event) => setExamType(event.target.value)}
              >
                <option value="mixed">Mixed questions</option>
                <option value="mcq">Multiple choice</option>
                <option value="true_false">True / False</option>
                <option value="short_answer">Short answer</option>
                <option value="code_tracing">Code tracing</option>
              </select>
            </div>

            <div>
              <label className="field-label" htmlFor="exam-duration">Time limit</label>
              <select
                id="exam-duration"
                value={examDuration}
                onChange={(event) => setExamDuration(Number(event.target.value))}
              >
                {[15, 30, 45, 60, 90, 120].map((minutes) => (
                  <option key={minutes} value={minutes}>{minutes} minutes</option>
                ))}
              </select>
            </div>
          </div>

          <div className="exam-info-strip">
            <div><Clock3 size={18} /><span>{examDuration} minutes</span></div>
            <div><ClipboardList size={18} /><span>{examCount} questions</span></div>
            <div><BrainCircuit size={18} /><span>AI-generated</span></div>
          </div>

          {examError && (
            <div className="error-message"><AlertCircle size={17} /> {examError}</div>
          )}

          <button
            className="primary-action generate-button"
            onClick={generateExam}
            disabled={examLoading || examTopic.trim().length < 2}
          >
            {examLoading ? (
              <><Loader2 className="spin" size={18} /> Generating Examination...</>
            ) : (
              <><Play size={18} fill="currentColor" /> Generate Examination</>
            )}
          </button>

          <p className="exam-note">
            Your examination will be generated using the existing ASTU CodeMentor AI examination system.
          </p>
        </section>
      )}

      {exam && (
        <>
          <div className="exam-live-header">
            <div>
              <span className="eyebrow">ACTIVE EXAMINATION</span>
              <h2>{exam.title}</h2>
              <p>{subjectLabels[examSubject]} · {exam.questions.length} questions</p>
            </div>
            <div className={`exam-timer ${timeLeft <= 60 ? "timer-warning" : ""}`}>
              <Timer size={20} />
              <div>
                <small>TIME REMAINING</small>
                <strong>{formatTime(timeLeft)}</strong>
              </div>
            </div>
          </div>

          {!gradeResult && (
            <div className="exam-progress-strip">
              <span>
                Answered: {Object.values(examAnswers).filter((answer) => answer.trim()).length}
                {" / "}{exam.questions.length}
              </span>
              <span>
                {Math.round(
                  (Object.values(examAnswers).filter((answer) => answer.trim()).length /
                    Math.max(1, exam.questions.length)) * 100
                )}% completed
              </span>
            </div>
          )}

          {exam.questions.map((question, index) => {
            const options = getOptions(question);
            const answer = examAnswers[String(question.id)] || "";

            return (
              <section className="workspace-card exam-question-card" key={String(question.id)}>
                <div className="question-topline">
                  <span className="question-number">QUESTION {index + 1}</span>
                  <span className="question-marks">{question.marks || 1} marks</span>
                  <span className="question-type">{question.type.replaceAll("_", " ")}</span>
                </div>

                <h3>{question.question}</h3>

                {question.code && (
                  <pre className="exam-code"><code>{question.code}</code></pre>
                )}

                {!gradeResult && options.length > 0 && (
                  <div className="exam-options">
                    {options.map(([key, value]) => (
                      <label
                        className={`exam-option ${answer === key ? "selected" : ""}`}
                        key={key}
                      >
                        <input
                          type="radio"
                          name={`question-${question.id}`}
                          value={key}
                          checked={answer === key}
                          onChange={() => updateExamAnswer(question.id, key)}
                        />
                        <span className="option-letter">{key}</span>
                        <span>{value}</span>
                      </label>
                    ))}
                  </div>
                )}

                {!gradeResult && options.length === 0 && question.type === "true_false" && (
                  <div className="exam-options true-false-options">
                    {["True", "False"].map((value) => (
                      <label className={`exam-option ${answer === value ? "selected" : ""}`} key={value}>
                        <input
                          type="radio"
                          name={`question-${question.id}`}
                          value={value}
                          checked={answer === value}
                          onChange={() => updateExamAnswer(question.id, value)}
                        />
                        <span>{value}</span>
                      </label>
                    ))}
                  </div>
                )}

                {!gradeResult && options.length === 0 && question.type !== "true_false" && (
                  <textarea
                    className="answer-textarea"
                    rows={question.type === "code_tracing" ? 3 : 4}
                    value={answer}
                    onChange={(event) => updateExamAnswer(question.id, event.target.value)}
                    placeholder={
                      question.type === "code_tracing"
                        ? "Enter the program output..."
                        : "Write your answer here..."
                    }
                  />
                )}

                {gradeResult && (() => {
                  const result = gradeResult.results.find(
                    (item) => String(item.question_id) === String(question.id)
                  );

                  if (!result) return null;

                  return (
                    <div className={`grading-feedback ${result.correct ? "feedback-correct" : "feedback-wrong"}`}>
                      <strong>
                        {result.correct ? "Correct answer" : "Incorrect answer"}
                      </strong>
                      <p>
                        <strong>Your answer:</strong>{" "}
                        {result.submitted_answer || "Not answered"}
                      </p>
                      <p>
                        <strong>Correct answer:</strong> {result.correct_answer}
                      </p>

                      {result.explanation && (
                        <p className="grading-explanation">{result.explanation}</p>
                      )}

                      {result.feedback && result.feedback.length > 0 && (
                        <div className="grading-feedback-details">
                          <strong>Answer evaluation</strong>
                          <ul>
                            {result.feedback.map((item, feedbackIndex) => (
                              <li key={feedbackIndex}>{item}</li>
                            ))}
                          </ul>
                        </div>
                      )}

                      {options.length > 0 && (
                        <div className="option-review">
                          <strong>Option-by-option review</strong>
                          {options.map(([key, value]) => {
                            const correctOption =
                              String(result.correct_answer).trim().toLowerCase() === key.toLowerCase() ||
                              String(result.correct_answer).trim().toLowerCase() === value.trim().toLowerCase();
                            const selectedOption =
                              String(result.submitted_answer).trim().toLowerCase() === key.toLowerCase() ||
                              String(result.submitted_answer).trim().toLowerCase() === value.trim().toLowerCase();
                            const optionExplanation = result.option_explanations?.[key];

                            return (
                              <div
                                className={`option-review-item ${
                                  correctOption ? "option-review-correct" : ""
                                } ${selectedOption && !correctOption ? "option-review-selected-wrong" : ""}`}
                                key={key}
                              >
                                <div className="option-review-heading">
                                  <span className="option-letter">{key}</span>
                                  <span>{value}</span>
                                  {correctOption && <small>Correct option</small>}
                                  {selectedOption && <small>Your choice</small>}
                                </div>
                                {optionExplanation && <p>{optionExplanation}</p>}
                              </div>
                            );
                          })}
                        </div>
                      )}

                      <div className="grading-marks">
                        <strong>
                          Marks: {result.marks_awarded} / {result.total_marks}
                        </strong>
                        {result.partial_credit && (
                          <span className="partial-credit-label">Partial credit awarded</span>
                        )}
                      </div>
                    </div>
                  );
                })()}
              </section>
            );
          })}

          {examSources.length > 0 && (
            <section className="workspace-card sources-section exam-sources">
              <h4><FileText size={17} /> Examination sources</h4>
              {examSources.map((source, index) => (
                <div className="source-item" key={`${source.id || index}-${source.file}`}>
                  <strong>[{source.id || `S${index + 1}`}]</strong>
                  <div>
                    <span>{source.file || "Course material"}</span>
                    <small>Page: {source.page ?? "Not available"}</small>
                  </div>
                </div>
              ))}
            </section>
          )}

          {examError && (
            <div className="error-message"><AlertCircle size={17} /> {examError}</div>
          )}

          {!gradeResult ? (
            <div className="exam-submit-bar">
              <span>
                {Object.values(examAnswers).filter((answer) => answer.trim()).length}
                {" "}of {exam.questions.length} answered
              </span>
              <button
                className="primary-action"
                onClick={() => void submitExam(false)}
                disabled={examGrading}
              >
                {examGrading ? (
                  <><Loader2 className="spin" size={17} /> Submitting...</>
                ) : (
                  <><CheckCircle2 size={17} /> Submit Examination</>
                )}
              </button>
            </div>
          ) : (
            <section className="workspace-card result-summary">
              <div className="result-icon"><GraduationCap size={30} /></div>
              <span className="eyebrow">EXAMINATION COMPLETED</span>
              <h2>{gradeResult.percentage}%</h2>
              <p>
                You earned {gradeResult.earned_marks} out of {gradeResult.total_marks} marks.
              </p>
              <button className="primary-action" onClick={resetExam}>
                <RotateCcw size={17} /> Start Another Examination
              </button>
            </section>
          )}
        </>
      )}
    </div>
  );

  // ------------------------------------------
  // AI AGENT PAGE
  // ------------------------------------------

  const renderAgent = () => (
    <div className="workspace-page agent-page">
      <div className="workspace-heading">
        <div>
          <span className="eyebrow"><BrainCircuit size={15} /> INTELLIGENT AI AGENT</span>
          <h2>Your Academic AI Assistant</h2>
          <p>Ask questions, explore concepts, and get help with programming.</p>
        </div>
        <div className="workspace-heading-icon agent-heading-icon">
          <Bot size={30} />
        </div>
      </div>

      <section className="workspace-card agent-workspace">
        <div className="agent-toolbar">
          <div className="agent-status">
            <span className="online-dot" />
            <strong>CodeMentor Agent</strong>
            <small>AI assistant</small>
          </div>
          <div className="agent-toolbar-actions">
            <select
              aria-label="Agent subject"
              value={agentSubject}
              onChange={(event) => setAgentSubject(event.target.value as Subject)}
            >
              <option value="python">Python</option>
              <option value="cpp">C++</option>
              <option value="dsa">DSA</option>
            </select>
            <button onClick={clearAgentConversation} title="Clear conversation">
              <RotateCcw size={16} /> Clear
            </button>
          </div>
        </div>

        <div className="agent-history-layout">
          <aside className="agent-history-panel">
            <div className="agent-history-heading">
              <strong>Chat history</strong>
              <button type="button" onClick={startNewAgentConversation} title="New chat" aria-label="New chat">
                <Plus size={16} />
              </button>
            </div>
            <input
              className="agent-history-search"
              value={agentHistorySearch}
              onChange={(event) => {
                setAgentHistorySearch(event.target.value);
                void refreshAgentHistory(event.target.value);
              }}
              placeholder="Search conversations..."
              aria-label="Search conversation history"
            />
            <div className="agent-history-list">
              {agentHistoryLoading && <small className="agent-history-empty">Loading history...</small>}
              {!agentHistoryLoading && agentConversations.length === 0 && (
                <small className="agent-history-empty">Your saved chats will appear here.</small>
              )}
              {agentConversations.map((conversation) => (
                <div className={`agent-history-item ${agentConversationId === conversation.id ? "active" : ""}`} key={conversation.id}>
                  <button className="agent-history-open" type="button" onClick={() => openAgentConversation(conversation.id)}>
                    <span>{conversation.title}</span>
                    <small>{conversation.subject.toUpperCase()} · {conversation.message_count || 0} messages</small>
                  </button>
                  <div className="agent-history-actions">
                    <button type="button" title="Rename" aria-label="Rename conversation" onClick={() => renameAgentConversation(conversation)}><Pencil size={13} /></button>
                    <button type="button" title="Delete" aria-label="Delete conversation" onClick={() => removeAgentConversation(conversation.id)}><Trash2 size={13} /></button>
                  </div>
                </div>
              ))}
            </div>
          </aside>
          <div className="agent-chat-main">
        <div className="agent-messages">
          {agentMessages.length === 0 && (
            <div className="agent-welcome">
              <div className="agent-welcome-icon"><Bot size={33} /></div>
              <h3>Hello! I'm CodeMentor AI.</h3>
              <p>
                I can search your ASTU course materials, explain programming
                concepts, and help you solve problems.
              </p>
              <div className="suggestion-chips">
                {[
                  "Explain pointers in C++",
                  "Teach me binary search",
                  "Help me understand Python loops",
                ].map((suggestion) => (
                  <button key={suggestion} onClick={() => setAgentInput(suggestion)}>
                    {suggestion}
                  </button>
                ))}
              </div>
            </div>
          )}

          {agentMessages.map((message, index) => (
            <div className={`chat-message ${message.role}`} key={`${index}-${message.role}`}>
              <div className="chat-avatar">
                {message.role === "assistant" ? <Bot size={19} /> : <User size={19} />}
              </div>
              <div className="chat-bubble">
                <strong>{message.role === "assistant" ? "CodeMentor AI" : "You"}</strong>
                <div className="chat-message-content markdown-content"><ReactMarkdown remarkPlugins={[remarkGfm]}>{message.content}</ReactMarkdown></div>

                {message.toolTrace && message.toolTrace.length > 0 && (
                  <div className="agent-tool-trace">
                    {message.toolTrace.map((trace, traceIndex) => (
                      <div key={`${trace.tool}-${traceIndex}`}>
                        <CheckCircle2 size={14} />
                        {trace.summary}
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {agentLoading && (
            <div className="chat-message assistant">
              <div className="chat-avatar"><Bot size={19} /></div>
              <div className="chat-bubble agent-thinking">
                <Loader2 className="spin" size={18} />
                CodeMentor is thinking and checking relevant information...
              </div>
            </div>
          )}
        </div>

        {agentError && (
          <div className="error-message"><AlertCircle size={17} /> {agentError}</div>
        )}

        <div className="agent-input-area">
          <textarea
            value={agentInput}
            onChange={(event) => setAgentInput(event.target.value)}
            onKeyDown={(event) => {
              if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();
                void sendAgentMessage();
              }
            }}
            placeholder="Ask CodeMentor anything about programming..."
            rows={2}
            maxLength={4000}
          />
          <button
            className="agent-send-button"
            onClick={sendAgentMessage}
            disabled={agentLoading || !agentInput.trim()}
            aria-label="Send message"
          >
            {agentLoading ? <Loader2 className="spin" size={19} /> : <Send size={19} />}
          </button>
        </div>
        <p className="agent-input-hint">Enter to send · Shift + Enter for a new line</p>
          </div>
        </div>
      </section>
    </div>
  );

  // ------------------------------------------
  // MAIN APPLICATION
  // ------------------------------------------

  const searchableItems: { title: string; detail: string; page: string; subject?: Subject; keywords: string }[] = [
    { title: "Dashboard", detail: "Overview and quick access", page: "Dashboard", keywords: "home overview stats courses" },
    { title: "Learning Mode", detail: "Ask questions and study course materials", page: "Learning Mode", keywords: "learn study tutor python cpp dsa" },
    { title: "Examination", detail: "Generate, take, and submit practice exams", page: "Examination", keywords: "exam test quiz assessment" },
    { title: "AI Agent", detail: "Chat with your programming assistant", page: "AI Agent", keywords: "chat assistant agent help debug" },
    { title: "Settings", detail: "Platform preferences", page: "Settings", keywords: "preferences configuration" },
    { title: "Python Programming", detail: "Open Python in Learning Mode", page: "Learning Mode", subject: "python" as Subject, keywords: "python coding programming" },
    { title: "C++ Programming", detail: "Open C++ in Learning Mode", page: "Learning Mode", subject: "cpp" as Subject, keywords: "cplusplus cpp coding programming" },
    { title: "Data Structures & Algorithms", detail: "Open DSA in Learning Mode", page: "Learning Mode", subject: "dsa" as Subject, keywords: "dsa algorithms data structures" },
  ];

  const filteredSearchItems = searchableItems.filter((item) => {
    const query = searchQuery.trim().toLowerCase();
    return query.length > 0 &&
      `${item.title} ${item.detail} ${item.keywords}`.toLowerCase().includes(query);
  });

  const openSearchItem = (item: (typeof searchableItems)[number]) => {
    if (item.subject) setLearningSubject(item.subject);
    selectPage(item.page);
    setSearchQuery("");
    setSearchOpen(false);
  };

  return (
    <main className="app-shell">
      <aside className={`sidebar ${sidebarOpen ? "sidebar-open" : ""}`}>
        <div className="brand">
          <div className="brand-icon"><GraduationCap size={27} /></div>
          <div>
            <h2>ASTU CodeMentor</h2>
            <span>AI Learning Platform</span>
          </div>
          <button
            className="mobile-close"
            onClick={() => setSidebarOpen(false)}
            aria-label="Close menu"
          >
            <X size={20} />
          </button>
        </div>

        <div className="sidebar-label">MENU</div>

        <nav className="navigation">
          {navigation.map((item) => {
            const Icon = item.icon;

            return (
              <button
                key={item.name}
                className={`nav-item ${activePage === item.name ? "active" : ""}`}
                onClick={() => selectPage(item.name)}
              >
                <Icon size={20} />
                <span>{item.name}</span>
                {activePage === item.name && <span className="active-indicator" />}
              </button>
            );
          })}
        </nav>

        <div className="sidebar-bottom">
          <div className="sidebar-label">PREFERENCES</div>
          <button
            className={`nav-item ${activePage === "Settings" ? "active" : ""}`}
            onClick={() => selectPage("Settings")}
          >
            <Settings size={20} />
            <span>Settings</span>
          </button>

          <div className="sidebar-help">
            <div className="help-icon"><BrainCircuit size={22} /></div>
            <h3>Need help learning?</h3>
            <p>Ask your AI learning assistant anytime.</p>
            <button onClick={() => selectPage("AI Agent")}>
              Ask AI <ChevronRight size={16} />
            </button>
          </div>

          <div className="profile">
            <div className="profile-avatar">H</div>
            <div className="profile-info">
              <strong>Student</strong>
              <span>ASTU Student</span>
            </div>
          </div>
        </div>
      </aside>

      {sidebarOpen && (
        <button
          className="sidebar-overlay"
          onClick={() => setSidebarOpen(false)}
          aria-label="Close sidebar"
        />
      )}

      <section className="main-content">
        <header className="topbar">
          <div className="topbar-left">
            <button
              className="mobile-menu"
              onClick={() => setSidebarOpen(true)}
              aria-label="Open menu"
            >
              <Menu size={23} />
            </button>
            <div>
              <span className="breadcrumb">Pages / {activePage}</span>
              <h1>{activePage}</h1>
            </div>
          </div>

          <div className="topbar-actions">
            <div className="search-box search-box-functional">
              <Search size={18} />
              <input
                value={searchQuery}
                placeholder="Search pages, courses..."
                aria-label="Search pages and courses"
                aria-expanded={searchOpen && searchQuery.trim().length > 0}
                aria-controls="global-search-results"
                onFocus={() => setSearchOpen(true)}
                onChange={(event) => {
                  setSearchQuery(event.target.value);
                  setSearchOpen(true);
                }}
                onKeyDown={(event) => {
                  if (event.key === "Escape") {
                    setSearchQuery("");
                    setSearchOpen(false);
                  }
                  if (event.key === "Enter" && filteredSearchItems.length > 0) {
                    event.preventDefault();
                    openSearchItem(filteredSearchItems[0]);
                  }
                }}
              />
              {searchQuery && (
                <button
                  type="button"
                  className="search-clear"
                  aria-label="Clear search"
                  onClick={() => {
                    setSearchQuery("");
                    setSearchOpen(true);
                  }}
                >
                  <X size={15} />
                </button>
              )}
              {searchOpen && searchQuery.trim().length > 0 && (
                <div className="search-results" id="global-search-results" role="listbox">
                  {filteredSearchItems.length > 0 ? (
                    filteredSearchItems.map((item) => (
                      <button
                        type="button"
                        className="search-result-item"
                        key={`${item.title}-${item.page}`}
                        role="option"
                        aria-selected="false"
                        onClick={() => openSearchItem(item)}
                      >
                        <span className="search-result-icon"><Search size={15} /></span>
                        <span className="search-result-copy">
                          <strong>{item.title}</strong>
                          <small>{item.detail}</small>
                        </span>
                        <ChevronRight size={16} />
                      </button>
                    ))
                  ) : (
                    <div className="search-no-results">
                      No matching pages or courses found.
                    </div>
                  )}
                </div>
              )}
            </div>
            <button className="notification-button" aria-label="Notifications">
              <Bell size={20} />
              <span />
            </button>
            <div className="topbar-avatar">H</div>
          </div>
        </header>

        {activePage === "Dashboard" && renderDashboard()}
        {activePage === "Learning Mode" && renderLearning()}
        {activePage === "Examination" && renderExamination()}
        {activePage === "AI Agent" && renderAgent()}

        {activePage === "Settings" && (
          <div className="placeholder-page">
            <div className="placeholder-icon"><Settings size={32} /></div>
            <h2>Settings</h2>
            <p>Additional account and learning preferences will be added here.</p>
            <button onClick={() => selectPage("Dashboard")}>Return to Dashboard</button>
          </div>
        )}
      </section>
    </main>
  );
}
