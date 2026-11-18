import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { QuestionType, QuizGradeResult, QuizQuestionOut } from "../lib/types";

type PracticeMode =
  | "dashboard"
  | "topic_wise"
  | "unit_wise"
  | "mock_test"
  | "university_style"
  | "numerical_drill"
  | "viva_prep";

export const ExamPractice: React.FC = () => {
  const [mode, setMode] = useState<PracticeMode>("dashboard");
  const [activeUnit, setActiveUnit] = useState<number>(1);

  // Questions and state
  const [questions, setQuestions] = useState<QuizQuestionOut[]>([]);
  const [currentQIndex, setCurrentQIndex] = useState<number>(0);
  const [userAnswers, setUserAnswers] = useState<Record<string, string>>({});
  const [markedForReview, setMarkedForReview] = useState<Set<string>>(new Set());
  
  // Timer for Mock Test
  const [secondsRemaining, setSecondsRemaining] = useState<number>(1800); // 30 minutes default
  const [timerActive, setTimerActive] = useState<boolean>(false);

  // Loading & grading
  const [loading, setLoading] = useState<boolean>(false);
  const [grading, setGrading] = useState<boolean>(false);
  const [gradeResult, setGradeResult] = useState<QuizGradeResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  // Dashboard Stats (persisted across sessions)
  const [stats, setStats] = useState<{
    totalAttempted: number;
    totalCorrect: number;
    completedExams: number;
    unitAccuracy: Record<number, { correct: number; total: number }>;
  }>(() => {
    try {
      const saved = localStorage.getItem("os_odyssey_exam_stats");
      if (saved) return JSON.parse(saved);
    } catch {}
    return {
      totalAttempted: 0,
      totalCorrect: 0,
      completedExams: 0,
      unitAccuracy: { 1: { correct: 0, total: 0 }, 2: { correct: 0, total: 0 }, 3: { correct: 0, total: 0 }, 4: { correct: 0, total: 0 } },
    };
  });

  // Timer interval
  useEffect(() => {
    let interval: ReturnType<typeof setInterval> | null = null;
    if (timerActive && secondsRemaining > 0 && !gradeResult) {
      interval = setInterval(() => {
        setSecondsRemaining((prev) => {
          if (prev <= 1) {
            clearInterval(interval!);
            submitExam();
            return 0;
          }
          return prev - 1;
        });
      }, 1000);
    }
    return () => {
      if (interval) clearInterval(interval);
    };
  }, [timerActive, secondsRemaining, gradeResult]);

  // Load questions for selected mode
  const launchMode = async (targetMode: PracticeMode, unitNum?: number) => {
    setLoading(true);
    setError(null);
    setGradeResult(null);
    setUserAnswers({});
    setMarkedForReview(new Set());
    setCurrentQIndex(0);
    setMode(targetMode);
    if (unitNum) setActiveUnit(unitNum);

    let queryUnit: number | undefined = unitNum ?? (targetMode === "unit_wise" ? activeUnit : undefined);
    let qType: QuestionType | undefined = undefined;
    let limit = 20;

    if (targetMode === "mock_test") {
      queryUnit = undefined; // all units
      limit = 25;
      setSecondsRemaining(1800); // 30 mins
      setTimerActive(true);
    } else if (targetMode === "numerical_drill") {
      qType = "numerical";
      limit = 20;
      setTimerActive(false);
    } else if (targetMode === "viva_prep") {
      qType = "viva";
      limit = 15;
      setTimerActive(false);
    } else if (targetMode === "university_style") {
      queryUnit = undefined;
      limit = 20;
      setSecondsRemaining(2400); // 40 mins
      setTimerActive(true);
    } else {
      setTimerActive(false);
    }

    try {
      const data = await api.getQuizzes({
        unit: queryUnit,
        question_type: qType,
        limit: limit,
      });
      setQuestions(data);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "QUIZ_ERROR", String(e)));
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerSelect = (qid: string, ans: string) => {
    setUserAnswers((prev) => {
      const updated = { ...prev, [qid]: ans };
      return updated;
    });
  };

  const toggleMarkForReview = (qid: string) => {
    setMarkedForReview((prev) => {
      const updated = new Set(prev);
      if (updated.has(qid)) updated.delete(qid);
      else updated.add(qid);
      return updated;
    });
  };

  const submitExam = async () => {
    if (questions.length === 0) return;
    setGrading(true);
    setError(null);
    setTimerActive(false);

    try {
      const submissions = questions.map((q) => ({
        question_id: q.id,
        answer: userAnswers[q.id] ?? "",
      }));
      const res = await api.gradeQuiz(submissions);
      setGradeResult(res);

      // Update student statistics
      setStats((prev) => {
        const nextStats = { ...prev };
        nextStats.totalAttempted += res.total_questions;
        nextStats.totalCorrect += res.correct_count;
        nextStats.completedExams += 1;

        res.results.forEach((r) => {
          const qObj = questions.find((q) => q.id === r.question_id);
          if (qObj && qObj.unit) {
            const uAcc = nextStats.unitAccuracy[qObj.unit] || { correct: 0, total: 0 };
            uAcc.total += 1;
            if (r.is_correct) uAcc.correct += 1;
            nextStats.unitAccuracy[qObj.unit] = uAcc;
          }
        });

        localStorage.setItem("os_odyssey_exam_stats", JSON.stringify(nextStats));
        return nextStats;
      });
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "GRADE_ERROR", String(e)));
    } finally {
      setGrading(false);
    }
  };

  const formatTimer = (secs: number) => {
    const mins = Math.floor(secs / 60);
    const rem = secs % 60;
    return `${mins.toString().padStart(2, "0")}:${rem.toString().padStart(2, "0")}`;
  };

  const currentQ = questions[currentQIndex];
  const overallAccuracy =
    stats.totalAttempted > 0 ? Math.round((stats.totalCorrect / stats.totalAttempted) * 100) : 0;

  // ---------------------------------------------------------------- DASHBOARD VIEW
  if (mode === "dashboard") {
    return (
      <div className="stack" style={{ gap: "28px" }}>
        <header className="stack" style={{ gap: "6px" }}>
          <div className="row">
            <Link to="/syllabus" className="small muted">
              ← Syllabus
            </Link>
            <span className="muted small">/</span>
            <span className="small muted">Assessment & Mastery</span>
          </div>
          <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start", flexWrap: "wrap", gap: "12px" }}>
            <div>
              <div className="eyebrow">EXAM PREPARATION MODULE</div>
              <h1 className="page-title">University Exam Practice & Self-Assessment</h1>
            </div>
          </div>
          <p className="page-lead">
            Authentic examination preparation platform designed for B.Tech Operating Systems students. Master conceptual
            MCQs, solve university-level numerical problems, and rehearse university viva questions with instant feedback.
          </p>
        </header>

        {/* Dashboard Analytics Cards */}
        <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))" }}>
          <div className="card stack" style={{ gap: "4px" }}>
            <div className="eyebrow">TOTAL QUESTIONS ATTEMPTED</div>
            <div style={{ fontSize: "28px", fontWeight: 800, color: "var(--ink)" }}>{stats.totalAttempted}</div>
            <div className="small muted">Questions solved across all sessions</div>
          </div>

          <div className="card stack" style={{ gap: "4px" }}>
            <div className="eyebrow">OVERALL ACCURACY</div>
            <div
              style={{
                fontSize: "28px",
                fontWeight: 800,
                color: overallAccuracy >= 75 ? "#10B981" : overallAccuracy >= 50 ? "#F59E0B" : "var(--accent)",
              }}
            >
              {overallAccuracy}%
            </div>
            <div className="small muted">{stats.totalCorrect} correct answers</div>
          </div>

          <div className="card stack" style={{ gap: "4px" }}>
            <div className="eyebrow">COMPLETED TEST SESSIONS</div>
            <div style={{ fontSize: "28px", fontWeight: 800, color: "var(--ink)" }}>{stats.completedExams}</div>
            <div className="small muted">Graded tests submitted</div>
          </div>

          <div className="card stack" style={{ gap: "4px" }}>
            <div className="eyebrow">SYLLABUS COVERAGE</div>
            <div style={{ fontSize: "28px", fontWeight: 800, color: "#3B82F6" }}>4 / 4 Units</div>
            <div className="small muted">All 52 curriculum topics ready</div>
          </div>
        </div>

        {/* Unit-Level Mastery Progress */}
        <div className="card stack" style={{ gap: "16px" }}>
          <div className="eyebrow">UNIT-LEVEL ACCURACY BREAKDOWN</div>
          <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(220px, 1fr))" }}>
            {[1, 2, 3, 4].map((u) => {
              const uData = stats.unitAccuracy[u] || { correct: 0, total: 0 };
              const pct = uData.total > 0 ? Math.round((uData.correct / uData.total) * 100) : 0;
              const unitNames = [
                "Foundations & Scheduling",
                "Concurrency, Deadlock & Memory",
                "Virtual Memory & I/O",
                "File Systems & Security",
              ];
              return (
                <div key={u} style={{ border: "1px solid var(--border)", borderRadius: "6px", padding: "12px" }}>
                  <div className="row" style={{ justifyContent: "space-between", marginBottom: "4px" }}>
                    <span style={{ fontWeight: 700, fontSize: "13px" }}>Unit {u}</span>
                    <span style={{ fontWeight: 700, fontSize: "13px", color: "var(--accent)" }}>{pct}%</span>
                  </div>
                  <div className="small muted" style={{ marginBottom: "8px", fontSize: "11px" }}>
                    {unitNames[u - 1]}
                  </div>
                  <div style={{ width: "100%", height: "6px", background: "var(--border)", borderRadius: "3px", overflow: "hidden" }}>
                    <div style={{ width: `${pct}%`, height: "100%", background: "var(--accent)", transition: "width 0.3s ease" }}></div>
                  </div>
                  <div className="small muted" style={{ marginTop: "6px", fontSize: "10px" }}>
                    {uData.correct} / {uData.total} correct
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* 6 Examination Practice Modes */}
        <div className="stack" style={{ gap: "16px" }}>
          <div className="eyebrow">SELECT PRACTICE OR EXAMINATION MODE</div>
          <div className="grid-cards" style={{ gridTemplateColumns: "repeat(auto-fit, minmax(280px, 1fr))" }}>
            {/* Mode 1 */}
            <div className="card stack" style={{ gap: "12px", justifyContent: "space-between" }}>
              <div>
                <span className="badge small" style={{ marginBottom: "8px" }}>MODE 1 · DRILL</span>
                <h3 style={{ margin: "4px 0", fontSize: "17px" }}>Unit-Wise Practice</h3>
                <p className="small muted" style={{ margin: "4px 0 12px 0", lineHeight: "1.5" }}>
                  Target all topics in an individual unit to reinforce concepts before moving to the next.
                </p>
                <div className="row" style={{ gap: "6px", flexWrap: "wrap" }}>
                  {[1, 2, 3, 4].map((u) => (
                    <button
                      key={u}
                      type="button"
                      className="btn btn-secondary small"
                      onClick={() => launchMode("unit_wise", u)}
                    >
                      Unit {u}
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Mode 2 */}
            <div className="card stack" style={{ gap: "12px", justifyContent: "space-between" }}>
              <div>
                <span className="badge small" style={{ marginBottom: "8px", background: "#FEF3C7", color: "#92400E" }}>
                  MODE 2 · TIMED
                </span>
                <h3 style={{ margin: "4px 0", fontSize: "17px" }}>Full Syllabus Mock Test</h3>
                <p className="small muted" style={{ margin: "4px 0 12px 0", lineHeight: "1.5" }}>
                  Timed 30-minute exam simulating end-semester university examinations across all 4 units with countdown timer.
                </p>
              </div>
              <button type="button" className="btn btn-primary" onClick={() => launchMode("mock_test")}>
                Start 30-Min Mock Test →
              </button>
            </div>

            {/* Mode 3 */}
            <div className="card stack" style={{ gap: "12px", justifyContent: "space-between" }}>
              <div>
                <span className="badge small" style={{ marginBottom: "8px", background: "#EFF6FF", color: "#1E40AF" }}>
                  MODE 3 · QUANTITATIVE
                </span>
                <h3 style={{ margin: "4px 0", fontSize: "17px" }}>Numerical Problem Practice</h3>
                <p className="small muted" style={{ margin: "4px 0 12px 0", lineHeight: "1.5" }}>
                  Focus strictly on computational calculations: CPU scheduling Gantt waiting times, EAT, Banker's Needs, and disk seek times.
                </p>
              </div>
              <button type="button" className="btn btn-primary" onClick={() => launchMode("numerical_drill")}>
                Start Numerical Practice →
              </button>
            </div>

            {/* Mode 4 */}
            <div className="card stack" style={{ gap: "12px", justifyContent: "space-between" }}>
              <div>
                <span className="badge small" style={{ marginBottom: "8px", background: "#F5F3FF", color: "#6D28D9" }}>
                  MODE 4 · ORAL EXAM
                </span>
                <h3 style={{ margin: "4px 0", fontSize: "17px" }}>Viva & Oral Exam Prep</h3>
                <p className="small muted" style={{ margin: "4px 0 12px 0", lineHeight: "1.5" }}>
                  Frequently asked professor questions during semester lab vivas with complete model answers.
                </p>
              </div>
              <button type="button" className="btn btn-primary" onClick={() => launchMode("viva_prep")}>
                Start Viva Preparation →
              </button>
            </div>

            {/* Mode 5 */}
            <div className="card stack" style={{ gap: "12px", justifyContent: "space-between" }}>
              <div>
                <span className="badge small" style={{ marginBottom: "8px", background: "#F0FDF4", color: "#166534" }}>
                  MODE 5 · UNIVERSITY EXAM
                </span>
                <h3 style={{ margin: "4px 0", fontSize: "17px" }}>University-Style Exam</h3>
                <p className="small muted" style={{ margin: "4px 0 12px 0", lineHeight: "1.5" }}>
                  Balanced 40-minute paper matching university marks distribution (2-mark short, 5-mark conceptual, 10-mark problems).
                </p>
              </div>
              <button type="button" className="btn btn-primary" onClick={() => launchMode("university_style")}>
                Take University Exam →
              </button>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // ---------------------------------------------------------------- ACTIVE EXAM / PRACTICE VIEW
  return (
    <div className="stack" style={{ gap: "24px" }}>
      {/* Top Examination Navigation Bar */}
      <header className="card row" style={{ justifyContent: "space-between", alignItems: "center", padding: "12px 20px" }}>
        <div className="row" style={{ gap: "12px", alignItems: "center" }}>
          <button
            type="button"
            className="btn btn-secondary small"
            onClick={() => {
              if (window.confirm("Return to Exam Dashboard? Your current test will be ended.")) {
                setMode("dashboard");
                setTimerActive(false);
              }
            }}
          >
            ← Exit to Dashboard
          </button>
          <span style={{ fontWeight: 700, fontSize: "15px" }}>
            {mode === "mock_test" && "Full Syllabus Mock Test"}
            {mode === "unit_wise" && `Unit ${activeUnit} Practice Drill`}
            {mode === "numerical_drill" && "Numerical Calculation Practice"}
            {mode === "viva_prep" && "Viva & Oral Exam Preparation"}
            {mode === "university_style" && "University-Style Examination"}
          </span>
        </div>

        <div className="row" style={{ gap: "16px", alignItems: "center" }}>
          {timerActive && (
            <div
              style={{
                fontFamily: "monospace",
                fontSize: "16px",
                fontWeight: 800,
                color: secondsRemaining < 300 ? "#EF4444" : "var(--ink)",
                background: secondsRemaining < 300 ? "#FEE2E2" : "var(--bg)",
                padding: "6px 12px",
                borderRadius: "6px",
                border: "1px solid var(--border)",
              }}
            >
              ⏱️ {formatTimer(secondsRemaining)}
            </div>
          )}

          {!gradeResult ? (
            <button
              type="button"
              className="btn btn-primary"
              disabled={grading || questions.length === 0}
              onClick={() => {
                if (window.confirm("Submit your examination for server-side evaluation?")) {
                  submitExam();
                }
              }}
            >
              {grading ? "Evaluating..." : "Submit Examination ✓"}
            </button>
          ) : (
            <button type="button" className="btn btn-primary" onClick={() => launchMode(mode)}>
              Retake Exam ↻
            </button>
          )}
        </div>
      </header>

      {error && (
        <div className="card" style={{ background: "#FEF2F2", borderColor: "#FCA5A5", color: "#991B1B" }}>
          <strong>Error [{error.code}]:</strong> {error.message}
        </div>
      )}

      {/* Results Banner if Graded */}
      {gradeResult && (
        <div
          className="card stack"
          style={{
            gap: "12px",
            background: gradeResult.score_percent >= 70 ? "#ECFDF5" : "#FEF2F2",
            borderColor: gradeResult.score_percent >= 70 ? "#34D399" : "#F87171",
            padding: "20px 24px",
          }}
        >
          <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
            <div>
              <div className="eyebrow" style={{ color: "var(--ink)" }}>OFFICIAL ASSESSMENT REPORT</div>
              <div style={{ fontSize: "26px", fontWeight: 800, marginTop: "4px" }}>
                Score: {gradeResult.score_percent}% ({gradeResult.correct_count} / {gradeResult.total_questions} Correct)
              </div>
            </div>
            <div style={{ textAlign: "right" }}>
              <div style={{ fontWeight: 700, fontSize: "14px" }}>
                Status: {gradeResult.score_percent >= 60 ? "PASSED WITH DISTINCTION" : "NEEDS REVISION"}
              </div>
              <div className="small muted">Detailed question solutions available below.</div>
            </div>
          </div>
        </div>
      )}

      {loading ? (
        <div className="card" style={{ textAlign: "center", padding: "40px" }}>
          Loading examination question bank...
        </div>
      ) : questions.length === 0 ? (
        <div className="card" style={{ textAlign: "center", padding: "40px" }}>
          No questions found for the selected criteria.
        </div>
      ) : (
        /* Main Exam Layout: Question Palette on Left, Active Question on Right */
        <div className="grid-2col" style={{ gridTemplateColumns: "280px 1fr", gap: "20px", alignItems: "start" }}>
          {/* Question Palette Sidebar */}
          <div className="card stack" style={{ gap: "14px" }}>
            <div className="eyebrow">QUESTION PALETTE ({questions.length})</div>
            <div
              style={{
                display: "grid",
                gridTemplateColumns: "repeat(5, 1fr)",
                gap: "8px",
              }}
            >
              {questions.map((q, idx) => {
                const isAnswered = userAnswers[q.id] !== undefined && userAnswers[q.id] !== "";
                const isMarked = markedForReview.has(q.id);
                const isCurrent = idx === currentQIndex;
                const gradingItem = gradeResult?.results.find((r) => r.question_id === q.id);

                let bg = "var(--bg)";
                let color = "var(--ink)";
                let border = "1px solid var(--border)";

                if (gradeResult && gradingItem) {
                  bg = gradingItem.is_correct ? "#10B981" : "#EF4444";
                  color = "#FFFFFF";
                } else if (isCurrent) {
                  border = "2px solid var(--accent)";
                  bg = "var(--card)";
                } else if (isMarked) {
                  bg = "#F59E0B";
                  color = "#FFFFFF";
                } else if (isAnswered) {
                  bg = "#3B82F6";
                  color = "#FFFFFF";
                }

                return (
                  <button
                    key={q.id}
                    type="button"
                    style={{
                      height: "36px",
                      borderRadius: "6px",
                      border: border,
                      background: bg,
                      color: color,
                      fontWeight: 700,
                      fontSize: "13px",
                      cursor: "pointer",
                    }}
                    onClick={() => setCurrentQIndex(idx)}
                  >
                    {idx + 1}
                  </button>
                );
              })}
            </div>

            {/* Palette Legend */}
            <div className="stack" style={{ gap: "6px", borderTop: "1px solid var(--border)", paddingTop: "12px", fontSize: "11px" }}>
              <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                <span style={{ width: "12px", height: "12px", borderRadius: "3px", background: "#3B82F6" }}></span>
                <span>Answered</span>
              </div>
              <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                <span style={{ width: "12px", height: "12px", borderRadius: "3px", background: "#F59E0B" }}></span>
                <span>Marked for Review</span>
              </div>
              <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                <span style={{ width: "12px", height: "12px", borderRadius: "3px", background: "var(--bg)", border: "1px solid var(--border)" }}></span>
                <span>Unanswered</span>
              </div>
            </div>
          </div>

          {/* Active Question Card */}
          {currentQ && (
            <div className="card stack" style={{ gap: "20px", padding: "24px" }}>
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                  <span className="badge" style={{ fontWeight: 800 }}>
                    Question {currentQIndex + 1} of {questions.length}
                  </span>
                  <span className="badge small">Unit {currentQ.unit}</span>
                  <span className="badge small" style={{ textTransform: "uppercase" }}>
                    {currentQ.type.replace("_", " ")}
                  </span>
                </div>
                {!gradeResult && (
                  <button
                    type="button"
                    className="btn btn-secondary small"
                    style={{
                      color: markedForReview.has(currentQ.id) ? "#F59E0B" : "inherit",
                      borderColor: markedForReview.has(currentQ.id) ? "#F59E0B" : "var(--border)",
                    }}
                    onClick={() => toggleMarkForReview(currentQ.id)}
                  >
                    ★ {markedForReview.has(currentQ.id) ? "Marked for Review" : "Mark for Review"}
                  </button>
                )}
              </div>

              {/* Question Text */}
              <div style={{ fontSize: "17px", fontWeight: 600, lineHeight: "1.6" }}>
                {currentQ.prompt}
              </div>

              {/* Options / Input Field */}
              {currentQ.options && currentQ.options.length > 0 ? (
                <div className="stack" style={{ gap: "10px" }}>
                  {currentQ.options.map((opt, optIdx) => {
                    const isSelected = userAnswers[currentQ.id] === opt;
                    const gradingInfo = gradeResult?.results.find((r) => r.question_id === currentQ.id);
                    const isGraded = Boolean(gradingInfo);
                    const isCorrectOpt = isGraded && String(gradingInfo?.correct_answer).trim() === opt.trim();

                    let optBg = "var(--bg)";
                    let optBorder = "1px solid var(--border)";

                    if (isGraded) {
                      if (isCorrectOpt) {
                        optBg = "#D1FAE5";
                        optBorder = "2px solid #10B981";
                      } else if (isSelected && !gradingInfo?.is_correct) {
                        optBg = "#FEE2E2";
                        optBorder = "2px solid #EF4444";
                      }
                    } else if (isSelected) {
                      optBg = "var(--card)";
                      optBorder = "2px solid var(--accent)";
                    }

                    return (
                      <label
                        key={optIdx}
                        className="row"
                        style={{
                          gap: "12px",
                          padding: "12px 16px",
                          borderRadius: "6px",
                          cursor: isGraded ? "default" : "pointer",
                          background: optBg,
                          border: optBorder,
                          alignItems: "center",
                        }}
                      >
                        <input
                          type="radio"
                          name={`q-${currentQ.id}`}
                          disabled={isGraded}
                          checked={isSelected}
                          onChange={() => handleAnswerSelect(currentQ.id, opt)}
                        />
                        <span style={{ fontSize: "14px", lineHeight: "1.5" }}>{opt}</span>
                      </label>
                    );
                  })}
                </div>
              ) : (
                /* Numerical / Short Answer Input */
                <div className="stack" style={{ gap: "8px", maxWidth: "400px" }}>
                  <label className="small" style={{ fontWeight: 600 }}>Your Numerical / Text Answer:</label>
                  <input
                    type="text"
                    disabled={Boolean(gradeResult)}
                    value={userAnswers[currentQ.id] || ""}
                    onChange={(e) => handleAnswerSelect(currentQ.id, e.target.value)}
                    placeholder="Enter numerical answer (e.g. 17 or 17.0)..."
                    style={{ padding: "10px 14px", fontSize: "15px", fontFamily: "monospace", borderRadius: "6px", border: "1px solid var(--border)" }}
                  />
                  {gradeResult && (
                    <div className="small" style={{ fontWeight: 600, color: gradeResult.results.find((r) => r.question_id === currentQ.id)?.is_correct ? "#10B981" : "#EF4444" }}>
                      Correct answer: {String(gradeResult.results.find((r) => r.question_id === currentQ.id)?.correct_answer)}
                    </div>
                  )}
                </div>
              )}

              {/* Step-by-Step Explanation Banner (Shown if graded) */}
              {gradeResult && (
                <div
                  className="card stack"
                  style={{
                    gap: "8px",
                    background: "#F8FAFC",
                    borderColor: "#CBD5E1",
                    padding: "14px 18px",
                  }}
                >
                  <div className="eyebrow" style={{ color: "#334155" }}>
                    STEP-BY-STEP WORKED SOLUTION & ACADEMIC PRINCIPLE
                  </div>
                  {gradeResult.results.find((r) => r.question_id === currentQ.id)?.explanation && (
                    <div style={{ fontSize: "14px", lineHeight: "1.6", whiteSpace: "pre-wrap" }}>
                      {gradeResult.results.find((r) => r.question_id === currentQ.id)?.explanation}
                    </div>
                  )}
                  <div style={{ marginTop: "6px" }}>
                    <Link
                      to={`/syllabus/${currentQ.topic_id}`}
                      className="small"
                      style={{ color: "var(--accent)", fontWeight: 600 }}
                    >
                      📖 Review full theoretical lesson for topic '{currentQ.topic_id}' →
                    </Link>
                  </div>
                </div>
              )}

              {/* Navigation Footer */}
              <div className="row" style={{ justifyContent: "space-between", alignItems: "center", borderTop: "1px solid var(--border)", paddingTop: "16px" }}>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={currentQIndex === 0}
                  onClick={() => setCurrentQIndex((prev) => Math.max(0, prev - 1))}
                >
                  ← Previous Question
                </button>
                <button
                  type="button"
                  className="btn btn-secondary"
                  disabled={currentQIndex === questions.length - 1}
                  onClick={() => setCurrentQIndex((prev) => Math.min(questions.length - 1, prev + 1))}
                >
                  Next Question →
                </button>
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
};
