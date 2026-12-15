
import { useEffect, useState } from "react";
import api from "../api/axios";
import "./CodingPractice.css";

const languages = ["python", "java", "cpp", "c"];

const defaultStarterCode = {
  python: `# Write your Python solution here

def solve():
    pass


if __name__ == "__main__":
    solve()
`,
  java: `import java.util.*;

public class Main {
    public static void main(String[] args) {
        Scanner sc = new Scanner(System.in);

        // Write your solution here

        sc.close();
    }
}
`,
  cpp: `#include <bits/stdc++.h>
using namespace std;

int main() {
    // Write your solution here

    return 0;
}
`,
  c: `#include <stdio.h>

int main() {
    // Write your solution here

    return 0;
}
`,
};

function getStarterCode(question, language) {
  const starter = question?.starter_code;

  if (typeof starter === "string" && starter.trim()) {
    return starter;
  }

  if (starter && typeof starter === "object") {
    const languageStarter =
      starter[language] ||
      starter[language.toUpperCase()] ||
      starter[language.toLowerCase()];

    if (typeof languageStarter === "string") {
      return languageStarter;
    }
  }

  return defaultStarterCode[language];
}

function CodingPractice() {
  const [questions, setQuestions] = useState([]);
  const [selectedQuestion, setSelectedQuestion] = useState(null);

  const [difficulty, setDifficulty] = useState("all");

  const [language, setLanguage] = useState("python");
  const [sourceCode, setSourceCode] = useState(
    defaultStarterCode.python
  );
  const [stdin, setStdin] = useState("");

  const [executionResult, setExecutionResult] = useState(null);
  const [running, setRunning] = useState(false);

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

      const fullQuestion = response.data;

      setSelectedQuestion(fullQuestion);

      setLanguage("python");
      setSourceCode(
        getStarterCode(fullQuestion, "python")
      );

      setStdin("");
      setExecutionResult(null);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load question details."
      );
    } finally {
      setDetailLoading(false);
    }
  }

  function handleLanguageChange(event) {
    const nextLanguage = event.target.value;

    setLanguage(nextLanguage);

    setSourceCode(
      getStarterCode(selectedQuestion, nextLanguage)
    );

    setExecutionResult(null);
  }

  async function runCode() {
    if (!selectedQuestion) {
      return;
    }

    const questionId =
      selectedQuestion.id || selectedQuestion._id;

    if (!sourceCode.trim()) {
      setError("Please write your code before running it.");
      return;
    }

    setRunning(true);
    setError("");
    setExecutionResult(null);

    const payload = {
      question_id: String(questionId),
      language,
      source_code: sourceCode,
      stdin,
    };

    try {
      // Step 1: Validate the selected language.
      await api.post("/code-execution/validate", payload);

      // Step 2: Execute code through Judge0.
      const response = await api.post(
        "/code-execution/run",
        payload
      );

      setExecutionResult(response.data);
    } catch (err) {
      const message =
        err.response?.data?.detail ||
        "Unable to execute code. Check your backend and Judge0 configuration.";

      setError(message);
    } finally {
      setRunning(false);
    }
  }

  function getDifficultyClass(value) {
    return (value || "medium").toLowerCase();
  }

  function getResultClass(status) {
    const value = (status || "").toLowerCase();

    if (value === "accepted") return "execution-success";

    if (
      value.includes("error") ||
      value.includes("exceeded") ||
      value === "runtime error"
    ) {
      return "execution-failure";
    }

    return "execution-warning";
  }

  return (
    <main className="coding-page">
      <section className="coding-heading">
        <p className="eyebrow">
          DEVELOP YOUR PROBLEM-SOLVING SKILLS
        </p>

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
              <p>
                Choose a problem based on your current skill level.
              </p>
            </div>

            <select
              value={difficulty}
              onChange={(event) =>
                setDifficulty(event.target.value)
              }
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
                const questionId =
                  question.id || question._id;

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

                      <span className="coding-card-icon">
                        {"</>"}
                      </span>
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
            onClick={() => {
              setSelectedQuestion(null);
              setExecutionResult(null);
              setError("");
            }}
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
                        <div
                          className="coding-test-case"
                          key={index}
                        >
                          <strong>Example {index + 1}</strong>

                          <p>
                            <b>Input:</b>
                            <code>{testCase.input}</code>
                          </p>

                          <p>
                            <b>Expected output:</b>
                            <code>
                              {testCase.expected_output}
                            </code>
                          </p>
                        </div>
                      )
                    )}
                  </>
                )}
              </div>

              {/* Code editor */}
              <section className="coding-editor-card">
                <div className="coding-editor-toolbar">
                  <div>
                    <h3>Code editor</h3>
                    <p>Write your solution below.</p>
                  </div>

                  <select
                    value={language}
                    onChange={handleLanguageChange}
                    aria-label="Programming language"
                  >
                    {languages.map((item) => (
                      <option value={item} key={item}>
                        {item === "cpp"
                          ? "C++"
                          : item.charAt(0).toUpperCase() +
                            item.slice(1)}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="coding-editor">
                  <div className="coding-editor-label">
                    <span>{language.toUpperCase()}</span>
                    <span>Source Code</span>
                  </div>

                  <textarea
                    value={sourceCode}
                    onChange={(event) => {
                      setSourceCode(event.target.value);
                      setExecutionResult(null);
                    }}
                    spellCheck="false"
                    autoCapitalize="off"
                    autoComplete="off"
                    autoCorrect="off"
                    aria-label="Source code editor"
                    placeholder="Write your solution here..."
                  />
                </div>

                <div className="coding-input-section">
                  <h3>Custom input (STDIN)</h3>

                  <p>
                    Enter input that your program should receive
                    while running.
                  </p>

                  <textarea
                    value={stdin}
                    onChange={(event) =>
                      setStdin(event.target.value)
                    }
                    spellCheck="false"
                    placeholder={"Example:\n5\n10 20 30 40 50"}
                    rows={5}
                    aria-label="Custom program input"
                  />
                </div>

                {error && (
                  <div className="coding-error">
                    {error}
                  </div>
                )}

                <button
                  className="coding-run-button"
                  onClick={runCode}
                  disabled={running || !sourceCode.trim()}
                >
                  {running ? (
                    "Running code..."
                  ) : (
                    <>
                      ▶ Run Code
                    </>
                  )}
                </button>
              </section>

              {/* Execution result */}
              {executionResult && (
                <section className="coding-result-card">
                  <div className="coding-result-heading">
                    <h3>Execution result</h3>

                    <span
                      className={`execution-status ${getResultClass(
                        executionResult.status
                      )}`}
                    >
                      {executionResult.status}
                    </span>
                  </div>

                  <div className="coding-metrics">
                    <div>
                      <span>Execution time</span>
                      <strong>
                        {executionResult.execution_time_ms ?? 0} ms
                      </strong>
                    </div>

                    <div>
                      <span>Memory used</span>
                      <strong>
                        {executionResult.memory_kb ?? 0} KB
                      </strong>
                    </div>
                  </div>

                  <h4>Program output</h4>

                  <pre className="coding-output">
                    {executionResult.output || "(No output)"}
                  </pre>

                  {executionResult.error && (
                    <>
                      <h4>Errors / compiler messages</h4>

                      <pre className="coding-error-output">
                        {executionResult.error}
                      </pre>
                    </>
                  )}
                </section>
              )}
            </>
          )}
        </section>
      )}
    </main>
  );
}

export default CodingPractice;
