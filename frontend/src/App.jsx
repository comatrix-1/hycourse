import React, { useState } from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import remarkMath from 'remark-math';
import rehypeKatex from 'rehype-katex';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import 'katex/dist/katex.min.css'; 
import './App.css';

// Helper to clean up the Latex for the markdown parser
const preprocessLaTeX = (content) => {
  if (!content) return "";
  const blockParsed = content.replace(/\\\[(.*?)\\\]/gs, '$$$1$$');
  const inlineParsed = blockParsed.replace(/\\\((.*?)\\\)/gs, '$$$1$$');
  return inlineParsed;
};

function App() {
  const [topic, setTopic] = useState('Quantum Computing');
  const [courseData, setCourseData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const generateCourse = async () => {
    setLoading(true);
    setError(null);
    setCourseData(null);

    try {
      const response = await fetch(`http://localhost:8080/create-course?topic=${encodeURIComponent(topic)}`);
      if (!response.ok) throw new Error("Failed to fetch course data");
      const data = await response.json();
      setCourseData(data.final_output);
    } catch (err) {
      console.error(err);
      setError("Error connecting to server. Ensure localhost:8080 is running.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-container">
      <header className="app-header">
        <div className="header-content">
          <h1>CourseAI Agent</h1>
        </div>
      </header>

      <main className="main-content">
        <div className="input-card">
          <label htmlFor="topic-input">What do you want to learn?</label>
          <div className="input-group">
            <input
              id="topic-input"
              type="text"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              placeholder="e.g., Quantum Computing, Roman History..."
            />
            <button onClick={generateCourse} disabled={loading}>
              {loading ? 'Generating...' : 'Generate Course'}
            </button>
          </div>
          {error && <div className="error-message">{error}</div>}
        </div>

        {courseData && (
          <article className="course-renderer">
            <ReactMarkdown
              children={preprocessLaTeX(courseData)} 
              remarkPlugins={[remarkGfm, remarkMath]}
              rehypePlugins={[rehypeKatex]}
              components={{
                // 1. Code Blocks
                code({node, inline, className, children, ...props}) {
                  const match = /language-(\w+)/.exec(className || '');
                  return !inline && match ? (
                    <div className="code-block-wrapper">
                      <div className="code-header">
                        <span>{match[1]}</span>
                      </div>
                      <SyntaxHighlighter
                        children={String(children).replace(/\n$/, '')}
                        style={vscDarkPlus}
                        language={match[1]}
                        PreTag="div"
                        {...props}
                      />
                    </div>
                  ) : (
                    <code className="inline-code" {...props}>
                      {children}
                    </code>
                  );
                },
                
                // 2. Table Container
                table: ({node, ...props}) => (
                  <div className="table-container">
                    <table {...props} />
                  </div>
                ),

                // 3. NEW: Custom Table Cell (Handles <br> tags)
                td: ({node, children, ...props}) => {
                  return (
                    <td {...props}>
                      {React.Children.map(children, (child) => {
                        // If the child is text and contains <br>, parse it
                        if (typeof child === 'string' && child.includes('<br>')) {
                          return child.split('<br>').map((part, index, array) => (
                            <React.Fragment key={index}>
                              {part}
                              {/* Add a line break if it's not the last part */}
                              {index < array.length - 1 && <br />}
                            </React.Fragment>
                          ));
                        }
                        return child;
                      })}
                    </td>
                  );
                }
              }}
            />
          </article>
        )}
      </main>
    </div>
  );
}

export default App;