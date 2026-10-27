import React, { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api, ApiError } from "../lib/api";
import type { DifficultyLevel, QuizGradeResult, QuizQuestionOut } from "../lib/types";

export const ExamPractice: React.FC = () => {
  const [unitFilter, setUnitFilter] = useState<number | undefined>(undefined);
  const [difficultyFilter, setDifficultyFilter] = useState<DifficultyLevel | undefined>(undefined);
  const [questions, setQuestions] = useState<QuizQuestionOut[]>([]);
  const [userAnswers, setUserAnswers] = useState<Record<string, string>>({});
  
  const [loading, setLoading] = useState(false);
  const [grading, setGrading] = useState(false);
  const [gradeResult, setGradeResult] = useState<QuizGradeResult | null>(null);
  const [error, setError] = useState<ApiError | null>(null);

  const fetchQuestions = async () => {
    setLoading(true);
    setError(null);
    setGradeResult(null);
    setUserAnswers({});
    try {
      const data = await api.getQuizzes({
        unit: unitFilter,
        difficulty: difficultyFilter,
        limit: 15,
      });
      setQuestions(data);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "QUIZ_ERROR", String(e)));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchQuestions();
  }, [unitFilter, difficultyFilter]);

  const handleOptionSelect = (qid: string, option: string) => {
    setUserAnswers((prev) => ({ ...prev, [qid]: option }));
  };

  const submitQuiz = async () => {
    if (questions.length === 0) return;
    setGrading(true);
    setError(null);
    try {
      const submissions = questions.map((q) => ({
        question_id: q.id,
        answer: userAnswers[q.id] ?? "",
      }));
      const res = await api.gradeQuiz(submissions);
      setGradeResult(res);
    } catch (e) {
      if (e instanceof ApiError) setError(e);
      else setError(new ApiError(0, "GRADE_ERROR", String(e)));
    } finally {
      setGrading(false);
    }
  };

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
        <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
          <div>
            <div className="eyebrow">EXAM PREPARATION · QUIZ ENGINE</div>
            <h1 className="page-title">University Exam Practice & Self-Assessment</h1>
          </div>
        </div>
        <p className="page-lead">
          Test your conceptual understanding and numerical calculation accuracy with syllabus-aligned MCQs and
          quantitative problems. Instant server-side grading with comprehensive explanations.
        </p>
      </header>

      {/* Filter Bar */}
      <div className="card row" style={{ gap: "16px", alignItems: "center", flexWrap: "wrap" }}>
        <div className="row" style={{ gap: "8px", alignItems: "center" }}>
          <span className="small muted" style={{ fontWeight: 600 }}>
            Unit:
          </span>
          <select
            className="select"
            value={unitFilter === undefined ? "all" : String(unitFilter)}
            onChange={(e) => setUnitFilter(e.target.value === "all" ? undefined : parseInt(e.target.value, 10))}
          >
            <option value="all">All Units (1 - 4)</option>
            <option value="1">Unit 1: Foundations & CPU Scheduling</option>
            <option value="2">Unit 2: Concurrency, Deadlocks & Memory</option>
            <option value="3">Unit 3: Virtual Memory & I/O</option>
            <option value="4">Unit 4: File Systems & Security</option>
          </select>
        </div>

        <div className="row" style={{ gap: "8px", alignItems: "center" }}>
          <span className="small muted" style={{ fontWeight: 600 }}>
            Difficulty:
          </span>
          <select
            className="select"
            value={difficultyFilter || "all"}
            onChange={(e) => setDifficultyFilter(e.target.value === "all" ? undefined : (e.target.value as DifficultyLevel))}
          >
            <option value="all">All Difficulties</option>
            <option value="beginner">Beginner</option>
            <option value="intermediate">Intermediate</option>
            <option value="advanced">Advanced</option>
          </select>
        </div>

        <button type="button" className="btn btn-sm" disabled={loading} onClick={fetchQuestions}>
          {loading ? "Loading..." : "Refresh Questions"}
        </button>
      </div>

      {error && (
        <div className="alert alert-error">
          <strong>Error [{error.code}]:</strong> {error.message}
        </div>
      )}

      {/* Grade Results Score Banner */}
      {gradeResult && (
        <div
          className="card row"
          style={{
            justifyContent: "space-between",
            alignItems: "center",
            background: gradeResult.score_percent >= 70 ? "#ECFDF5" : "#FEF2F2",
            borderColor: gradeResult.score_percent >= 70 ? "#34D399" : "#F87171",
            padding: "20px 24px",
          }}
        >
          <div>
            <div className="eyebrow" style={{ color: "var(--ink)" }}>ASSESSMENT RESULTS</div>
            <div style={{ fontSize: "24px", fontWeight: 800, marginTop: "4px" }}>
              Score: {gradeResult.score_percent}% ({gradeResult.correct_count} / {gradeResult.total_questions} Correct)
            </div>
          </div>
          <button type="button" className="btn btn-primary" onClick={fetchQuestions}>
            Practice Another Set →
          </button>
        </div>
      )}

      {/* Question List */}
      <div className="stack" style={{ gap: "20px" }}>
        {questions.map((q, idx) => {
          const gradingInfo = gradeResult?.results.find((r) => r.question_id === q.id);
          const isGraded = Boolean(gradingInfo);

          return (
            <div
              key={q.id}
              className="card stack"
              style={{
                gap: "14px",
                borderLeft: isGraded
                  ? gradingInfo?.is_correct
                    ? "6px solid #10B981"
                    : "6px solid #EF4444"
                  : "1px solid var(--border)",
              }}
            >
              <div className="row" style={{ justifyContent: "space-between", alignItems: "flex-start" }}>
                <div className="row" style={{ gap: "8px", alignItems: "center" }}>
                  <span className="badge" style={{ fontWeight: 700 }}>
                    Question {idx + 1}
                  </span>
                  <span className="badge small">Unit {q.unit}</span>
                  <span className="badge small" style={{ textTransform: "uppercase" }}>
                    {q.difficulty}
                  </span>
                </div>
                {isGraded && (
                  <span
                    style={{
                      fontWeight: 700,
                      fontSize: "13px",
                      color: gradingInfo?.is_correct ? "#10B981" : "#EF4444",
                    }}
                  >
                    {gradingInfo?.is_correct ? "✓ Correct" : "✗ Incorrect"}
                  </span>
                )}
              </div>

              <div style={{ fontSize: "16px", fontWeight: 600, lineHeight: "1.5" }}>
                {q.prompt}
              </div>

              {/* MCQ Options */}
              {q.options && (
                <div className="stack" style={{ gap: "8px" }}>
                  {q.options.map((opt, optIdx) => {
                    const isSelected = userAnswers[q.id] === opt;
                    const isCorrectOpt = isGraded && String(gradingInfo?.correct_answer).trim() === opt.trim();
                    let optBg = "var(--bg)";
                    let optBorder = "var(--border)";

                    if (isGraded) {
                      if (isCorrectOpt) {
                        optBg = "#D1FAE5";
                        optBorder = "#34D399";
                      } else if (isSelected && !gradingInfo?.is_correct) {
                        optBg = "#FEE2E2";
                        optBorder = "#F87171";
                      }
                    } else if (isSelected) {
                      optBg = "var(--card)";
                      optBorder = "var(--accent)";
                    }

                    return (
                      <label
                        key={optIdx}
                        className="row"
                        style={{
                          gap: "10px",
                          padding: "10px 14px",
                          borderRadius: "6px",
                          cursor: isGraded ? "default" : "pointer",
                          background: optBg,
                          border: `1px solid ${optBorder}`,
                          alignItems: "center",
                        }}
                      >
                        <input
                          type="radio"
                          name={`q-${q.id}`}
                          disabled={isGraded}
                          checked={isSelected}
                          onChange={() => handleOptionSelect(q.id, opt)}
                        />
                        <span style={{ fontSize: "14px" }}>{opt}</span>
                      </label>
                    );
                  })}
                </div>
              )}

              {/* Numerical Input */}
              {!q.options && (
                <div className="stack" style={{ gap: "6px", maxWidth: "280px" }}>
                  <label className="small muted">Enter Numerical Result:</label>
                  <input
                    type="number"
                    step="any"
                    className="input"
                    disabled={isGraded}
                    value={userAnswers[q.id] ?? ""}
                    onChange={(e) => handleOptionSelect(q.id, e.target.value)}
                    placeholder="e.g. 17.5"
                  />
                  {isGraded && (
                    <div className="small" style={{ fontWeight: 600 }}>
                      Correct Answer: {String(gradingInfo?.correct_answer)}
                    </div>
                  )}
                </div>
              )}

              {/* Explanation Dropdown / Box upon grading */}
              {isGraded && gradingInfo && (
                <div
                  style={{
                    background: "var(--bg)",
                    padding: "12px 16px",
                    borderRadius: "6px",
                    border: "1px dashed var(--border)",
                    fontSize: "13px",
                    lineHeight: "1.5",
                  }}
                >
                  <strong style={{ color: "var(--ink)", display: "block", marginBottom: "4px" }}>
                    Solution & Conceptual Explanation:
                  </strong>
                  <p style={{ margin: 0, color: "var(--muted)" }}>{gradingInfo.explanation}</p>
                </div>
              )}
            </div>
          );
        })}
      </div>

      {questions.length > 0 && !gradeResult && (
        <div className="row" style={{ justifyContent: "center", marginTop: "12px" }}>
          <button
            type="button"
            className="btn btn-primary"
            style={{ padding: "12px 32px", fontSize: "15px" }}
            disabled={grading || Object.keys(userAnswers).length === 0}
            onClick={submitQuiz}
          >
            {grading ? "Submitting for Grading..." : "Submit Answers for Server Grading"}
          </button>
        </div>
      )}
    </div>
  );
};
