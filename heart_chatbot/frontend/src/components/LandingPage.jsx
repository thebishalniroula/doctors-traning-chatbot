import { Link } from "react-router-dom";

function HeartECG() {
  return (
    <svg
      viewBox="0 0 400 80"
      className="ecg-line"
      xmlns="http://www.w3.org/2000/svg"
    >
      <polyline
        points="0,40 60,40 80,40 90,10 100,70 110,20 120,55 130,40 200,40 260,40 280,40 290,10 300,70 310,20 320,55 330,40 400,40"
        fill="none"
        stroke="#f43f5e"
        strokeWidth="2.5"
        strokeLinecap="round"
        strokeLinejoin="round"
      />
    </svg>
  );
}

export default function LandingPage() {
  return (
    <div className="landing">
      {/* Nav */}
      <nav className="landing-nav">
        <div className="landing-nav-inner">
          <div className="landing-logo">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none">
              <path
                d="M12 21.593c-5.63-5.539-11-10.297-11-14.402 0-3.791 3.068-5.191 5.281-5.191 1.312 0 4.151.501 5.719 4.457 1.59-3.968 4.464-4.447 5.726-4.447 2.54 0 5.274 1.621 5.274 5.181 0 4.069-5.136 8.625-11 14.402z"
                fill="#f43f5e"
              />
            </svg>
            <span>CardioTrain AI</span>
          </div>
          <div className="landing-nav-links">
            <a href="#features">Features</a>
            <a href="#how-it-works">How It Works</a>
            <Link to="/login" className="nav-signin">
              Sign In
            </Link>
            <Link to="/register" className="nav-cta">
              Get Started
            </Link>
          </div>
        </div>
      </nav>

      {/* Hero */}
      <section className="hero">
        <div className="hero-badge">
          <span className="pulse-dot" />
          AI-Powered Medical Training
        </div>
        <h1 className="hero-title">
          Train Smarter.
          <br />
          <span className="hero-title-accent">Diagnose Better.</span>
        </h1>
        <p className="hero-subtitle">
          CardioTrain AI puts you face-to-face with AI-simulated cardiac
          patients. Practice clinical questioning, sharpen your instincts, and
          get instant feedback powered by machine learning trained on real
          cardiology data.
        </p>
        <div className="hero-actions">
          <Link to="/register" className="btn-hero-primary">
            Start Training Free
          </Link>
          <Link to="/login" className="btn-hero-secondary">
            Sign In
          </Link>
        </div>
        <div className="ecg-container">
          <HeartECG />
        </div>
        <div className="hero-stats">
          <div className="hero-stat">
            <span className="stat-number">ML</span>
            <span className="stat-label">Random Forest Model</span>
          </div>
          <div className="stat-divider" />
          <div className="hero-stat">
            <span className="stat-number">Real</span>
            <span className="stat-label">Cardiology Datasets</span>
          </div>
          <div className="stat-divider" />
          <div className="hero-stat">
            <span className="stat-number">NLP</span>
            <span className="stat-label">Patient Responses</span>
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="features-section" id="features">
        <div className="section-header">
          <h2>Everything you need to master cardiac diagnosis</h2>
          <p>
            A complete training platform built for medical professionals who
            want to learn by doing.
          </p>
        </div>
        <div className="features-grid">
          <div className="feature-card-landing">
            <div className="feature-icon-wrap teal">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" />
                <circle cx="12" cy="7" r="4" />
              </svg>
            </div>
            <h3>Realistic AI Patients</h3>
            <p>
              Each session generates a unique patient with real symptom
              profiles, medical history, and natural language responses — no two
              consultations are the same.
            </p>
          </div>
          <div className="feature-card-landing">
            <div className="feature-icon-wrap blue">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z" />
              </svg>
            </div>
            <h3>Natural Clinical Dialogue</h3>
            <p>
              Conduct realistic patient interviews using free-form text. Ask
              about symptoms, pain level, family history — the AI patient
              responds contextually.
            </p>
          </div>
          <div className="feature-card-landing">
            <div className="feature-icon-wrap purple">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <polyline points="22 12 18 12 15 21 9 3 6 12 2 12" />
              </svg>
            </div>
            <h3>Instant Diagnosis Feedback</h3>
            <p>
              Submit your diagnosis and get immediate, detailed feedback from
              our Random Forest model trained on verified cardiac data — know
              exactly where you went right or wrong.
            </p>
          </div>
          <div className="feature-card-landing">
            <div className="feature-icon-wrap amber">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z" />
                <polyline points="14 2 14 8 20 8" />
                <line x1="16" y1="13" x2="8" y2="13" />
                <line x1="16" y1="17" x2="8" y2="17" />
                <polyline points="10 9 9 9 8 9" />
              </svg>
            </div>
            <h3>Session History</h3>
            <p>
              Every consultation is saved to your private account. Review past
              sessions, revisit your reasoning, and track how your diagnostic
              accuracy improves over time.
            </p>
          </div>
          <div className="feature-card-landing">
            <div className="feature-icon-wrap rose">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <path d="M22 12h-4l-3 9L9 3l-3 9H2" />
              </svg>
            </div>
            <h3>Heart Disease Focus</h3>
            <p>
              Specialized for cardiology — the leading cause of mortality
              worldwide. Every case is crafted around real-world cardiac
              presentations including CAD, arrhythmias, and more.
            </p>
          </div>
          <div className="feature-card-landing">
            <div className="feature-icon-wrap green">
              <svg
                width="22"
                height="22"
                viewBox="0 0 24 24"
                fill="none"
                stroke="currentColor"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              >
                <rect x="3" y="11" width="18" height="11" rx="2" ry="2" />
                <path d="M7 11V7a5 5 0 0 1 10 0v4" />
              </svg>
            </div>
            <h3>Private & Secure</h3>
            <p>
              Your sessions and performance data are encrypted and stored
              securely. Only you can access your training history — no data is
              shared with third parties.
            </p>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="how-section" id="how-it-works">
        <div className="section-header">
          <h2>How it works</h2>
          <p>
            From zero to expert-level cardiology training in four simple steps.
          </p>
        </div>
        <div className="steps">
          <div className="step">
            <div className="step-number">01</div>
            <div className="step-content">
              <h3>Create Your Account</h3>
              <p>
                Sign up with your name and email. Your account keeps your
                training history private and secure across sessions.
              </p>
            </div>
          </div>
          <div className="step-connector" />
          <div className="step">
            <div className="step-number">02</div>
            <div className="step-content">
              <h3>Start a Consultation</h3>
              <p>
                Click "New Session" and meet your AI patient — each one has
                unique vitals, symptoms, and history generated from real cardiac
                datasets.
              </p>
            </div>
          </div>
          <div className="step-connector" />
          <div className="step">
            <div className="step-number">03</div>
            <div className="step-content">
              <h3>Interview the Patient</h3>
              <p>
                Ask questions in natural language. The patient responds
                contextually. Gather enough information to build your clinical
                picture.
              </p>
            </div>
          </div>
          <div className="step-connector" />
          <div className="step">
            <div className="step-number">04</div>
            <div className="step-content">
              <h3>Submit & Learn</h3>
              <p>
                Make your diagnosis. Our ML model evaluates it against the
                ground truth and explains the key clinical markers you may have
                missed.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="cta-section">
        <div className="cta-inner">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="#f43f5e">
            <path d="M12 21.593c-5.63-5.539-11-10.297-11-14.402 0-3.791 3.068-5.191 5.281-5.191 1.312 0 4.151.501 5.719 4.457 1.59-3.968 4.464-4.447 5.726-4.447 2.54 0 5.274 1.621 5.274 5.181 0 4.069-5.136 8.625-11 14.402z" />
          </svg>
          <h2>Ready to sharpen your diagnostic skills?</h2>
          <p>
            Join doctors already using CardioTrain AI to practice real-world
            cardiac cases with zero risk to patients.
          </p>
          <Link to="/register" className="btn-hero-primary btn-cta-large">
            Get Started Free
          </Link>
          <p className="cta-note">No credit card required. Free to use.</p>
        </div>
      </section>

      {/* Footer */}
      <footer className="landing-footer">
        <div className="footer-inner">
          <div className="landing-logo">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="#f43f5e">
              <path d="M12 21.593c-5.63-5.539-11-10.297-11-14.402 0-3.791 3.068-5.191 5.281-5.191 1.312 0 4.151.501 5.719 4.457 1.59-3.968 4.464-4.447 5.726-4.447 2.54 0 5.274 1.621 5.274 5.181 0 4.069-5.136 8.625-11 14.402z" />
            </svg>
            <span>CardioTrain AI</span>
          </div>
          <p className="footer-copy">
            © 2025 CardioTrain AI. Built for medical education.
          </p>
          <div className="footer-links">
            <Link to="/login">Sign In</Link>
            <Link to="/register">Register</Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
