
import { useEffect, useState } from "react";
import api from "../api/axios";
import "./CodingPractice.css";

function CodingPractice() {
  const [questions, setQuestions] = useState([]);
  const [selectedQuestion, setSelectedQuestion] = useState(null);

  const [difficulty, setDifficulty] = useState("all");

  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    fetchQuestions();
  }, [difficulty]);

  async function fetchQuestions() {
    setLoading(true);
    setError("");
    setSelectedQuestion(null);

    try {
      const params = {};

      if (difficulty !== "all") {
        params.difficulty = difficulty;
      }

      const response = await api.get("/coding/questions/", {
        params,
      });

      // Supports either a direct list or a wrapped response.
      const data = response.data;
      const questionList = Array.isArray(data)
        ? data
        : data.questions || data.items || [];

      setQuestions(questionList);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load coding questions. Please try again."
      );
    } finally {
      setLoading(false);
    }
  }

  async function openQuestion(question) {
    const questionId = question.id || question._id;

    if (!questionId) {
      setError("Question ID is missing.");
      return;
    }

    setDetailLoading(true);
    setError("");

    try {
      const response = await api.get(
        `/coding/questions/${questionId}`
      );

      setSelectedQuestion(response.data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load question details."
      );
    } finally {
      setDetailLoading(false);
    }
  }

  function getDifficultyClass(value) {
    return (value || "medium").toLowerCase();
  }

  return (
    <main className="coding-page">
      <section className="coding-heading">
        <p className="eyebrow">DEVELOP YOUR PROBLEM-SOLVING SKILLS</p>

        <h1>Coding Practice</h1>

        <p>
          Solve programming challenges, improve your logic, and
          prepare for technical interviews.
        </p>
      </section>

      {!selectedQuestion ? (
        <>
          <section className="coding-toolbar">
            <div>
              <h2>Practice questions</h2>
              <p>Choose a problem based on your current skill level.</p>
            </div>

            <select
              value={difficulty}
              onChange={(event) => setDifficulty(event.target.value)}
              aria-label="Filter questions by difficulty"
            >
              <option value="all">All difficulties</option>
              <option value="easy">Easy</option>
              <option value="medium">Medium</option>
              <option value="hard">Hard</option>
            </select>
          </section>

          {error && (
            <div className="coding-error">
              {error}
              <button onClick={fetchQuestions}>Retry</button>
            </div>
          )}

          {loading ? (
            <div className="coding-empty">
              Loading coding questions...
            </div>
          ) : questions.length === 0 ? (
            <div className="coding-empty">
              <span>💻</span>
              <h3>No questions available</h3>
              <p>
                There are currently no questions for this difficulty.
              </p>
            </div>
          ) : (
            <section className="coding-question-grid">
              {questions.map((question) => {
                const questionId = question.id || question._id;

                return (
                  <article
                    className="coding-question-card"
                    key={questionId}
                  >
                    <div className="coding-card-top">
                      <span
                        className={`difficulty-badge ${getDifficultyClass(
                          question.difficulty
                        )}`}
                      >
                        {question.difficulty || "Medium"}
                      </span>

                      <span className="coding-card-icon">{"</>"}</span>
                    </div>

                    <h3>{question.title}</h3>

                    <p className="coding-description">
                      {question.description}
                    </p>

                    <div className="coding-topics">
                      {(question.topics || []).map((topic) => (
                        <span key={topic}>{topic}</span>
                      ))}
                    </div>

                    <button
                      className="coding-open-button"
                      onClick={() => openQuestion(question)}
                    >
                      Solve problem <span>→</span>
                    </button>
                  </article>
                );
              })}
            </section>
          )}
        </>
      ) : (
        <section className="coding-detail">
          <button
            className="coding-back-button"
            onClick={() => setSelectedQuestion(null)}
          >
            ← Back to questions
          </button>

          {detailLoading ? (
            <div className="coding-empty">
              Loading question details...
            </div>
          ) : (
            <>
              <div className="coding-detail-header">
                <div>
                  <span
                    className={`difficulty-badge ${getDifficultyClass(
                      selectedQuestion.difficulty
                    )}`}
                  >
                    {selectedQuestion.difficulty || "Medium"}
                  </span>

                  <h2>{selectedQuestion.title}</h2>
                </div>
              </div>

              <div className="coding-detail-card">
                <h3>Problem description</h3>

                <p className="coding-problem-description">
                  {selectedQuestion.description}
                </p>

                {selectedQuestion.constraints?.length > 0 && (
                  <>
                    <h3>Constraints</h3>

                    <ul>
                      {selectedQuestion.constraints.map(
                        (constraint, index) => (
                          <li key={index}>{constraint}</li>
                        )
                      )}
                    </ul>
                  </>
                )}

                {selectedQuestion.topics?.length > 0 && (
                  <>
                    <h3>Topics</h3>

                    <div className="coding-topics">
                      {selectedQuestion.topics.map((topic) => (
                        <span key={topic}>{topic}</span>
                      ))}
                    </div>
                  </>
                )}

                {selectedQuestion.sample_test_cases?.length > 0 && (
                  <>
                    <h3>Sample test cases</h3>

                    {selectedQuestion.sample_test_cases.map(
                      (testCase, index) => (
                        <div className="coding-test-case" key={index}>
                          <strong>Example {index + 1}</strong>

                          <p>
                            <b>Input:</b>
                            <code>{testCase.input}</code>
                          </p>

                          <p>
                            <b>Expected output:</b>
                            <code>{testCase.expected_output}</code>
                          </p>
                        </div>
                      )
                    )}
                  </>
                )}

                {selectedQuestion.starter_code &&
                  Object.keys(selectedQuestion.starter_code).length > 0 && (
                    <>
                      <h3>Starter code</h3>

                      <pre className="coding-starter-code">
                        {JSON.stringify(
                          selectedQuestion.starter_code,
                          null,
                          2
                        )}
                      </pre>
                    </>
                  )}
              </div>

              <div className="coding-coming-next">
                <span>🚀</span>
                <div>
                  <h3>Ready to write your solution?</h3>
                  <p>
                    The code editor and execution environment will be
                    connected in Lesson 2.
                  </p>
                </div>
              </div>
            </>
          )}
        </section>
      )}
    </main>
  );
}

export default CodingPractice;
