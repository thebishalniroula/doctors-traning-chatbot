import React, { useState } from "react";
import { CheckIcon, CrossIcon, CloseIcon } from "./Icons";

function FlagDot({ flag }) {
  const colors = { high: "#ef4444", medium: "#f59e0b", low: "#64748b" };
  const labels = { high: "High", medium: "Medium", low: "Low" };
  const color = colors[flag] || colors.low;
  return (
    <span className="flag-dot-wrap">
      <svg width="8" height="8" viewBox="0 0 8 8">
        <circle cx="4" cy="4" r="4" fill={color} />
      </svg>
      <span className="flag-label" style={{ color }}>{labels[flag] || flag}</span>
    </span>
  );
}

export default function DiagnosisResult({ result, onDismiss }) {
  const { actual, confidence, correct, explanation } = result;
  const [showDetails, setShowDetails] = useState(true);
  const exp = explanation || {};

  return (
    <div className={"diagnosis-result-card " + (correct ? "correct" : "incorrect")}>

      {/*  Top bar: correct / incorrect  */}
      <div className="dr-topbar">
        <div className="dr-topbar-left">
          {correct ? <CheckIcon size={20} /> : <CrossIcon size={20} />}
          <span className="dr-verdict-text">
            {correct ? "Correct Diagnosis!" : "Incorrect Diagnosis"}
          </span>
        </div>
        <button className="dismiss-btn" onClick={onDismiss}>
          <CloseIcon size={14} color="#94a3b8" />
        </button>
      </div>

      {/*  Verdict block  */}
      <div className="dr-verdict-block">
        <div className={"dr-verdict-badge " + (actual === "Heart Disease" ? "badge-disease" : "badge-normal")}>
          {actual}
        </div>
        {exp.verdict_label && (
          <div className="dr-verdict-label">{exp.verdict_label}</div>
        )}
        {exp.disease_type && (
          <div className="dr-disease-type">
            <span className="dr-dt-label">Condition:</span>
            <span className="dr-dt-value">{exp.disease_type}</span>
          </div>
        )}
        <div className="dr-confidence-row">
          <span className="dr-conf-label">Model confidence</span>
          <span className="dr-conf-bar-wrap">
            <span
              className={"dr-conf-bar " + (actual === "Heart Disease" ? "bar-disease" : "bar-normal")}
              style={{ width: confidence + "%" }}
            />
          </span>
          <span className="dr-conf-pct">{confidence}%</span>
        </div>
      </div>

      {/*  Summary  */}
      {exp.reason_summary && (
        <div className="dr-summary">{exp.reason_summary}</div>
      )}

      {/*  Toggle details  */}
      <button className="dr-toggle-btn" onClick={() => setShowDetails(!showDetails)}>
        {showDetails ? "▲ Hide clinical breakdown" : "▼ Show clinical breakdown"}
      </button>

      {showDetails && (
        <div className="dr-details">

          {/* Risk factors */}
          {exp.risk_factors && exp.risk_factors.length > 0 && (
            <div className="dr-section">
              <div className="dr-section-title risk-title">
                <svg width="13" height="13" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="10" fill="#ef4444" opacity="0.2"/>
                  <line x1="10" y1="5" x2="10" y2="12" stroke="#ef4444" strokeWidth="2" strokeLinecap="round"/>
                  <circle cx="10" cy="15" r="1.2" fill="#ef4444"/>
                </svg>
                Risk Factors Identified
              </div>
              <div className="dr-factors-list">
                {exp.risk_factors.map((f, i) => (
                  <div key={i} className="dr-factor-row">
                    <FlagDot flag={f.flag} />
                    <div className="dr-factor-content">
                      <span className="dr-factor-label">{f.label}</span>
                      <span className="dr-factor-value">{f.value}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Protective factors */}
          {exp.protective_factors && exp.protective_factors.length > 0 && (
            <div className="dr-section">
              <div className="dr-section-title protect-title">
                <svg width="13" height="13" viewBox="0 0 20 20" fill="none">
                  <circle cx="10" cy="10" r="10" fill="#16a34a" opacity="0.2"/>
                  <polyline points="5,10 8.5,13.5 15,7" stroke="#16a34a" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                </svg>
                Protective / Normal Findings
              </div>
              <div className="dr-factors-list">
                {exp.protective_factors.map((f, i) => (
                  <div key={i} className="dr-factor-row">
                    <svg width="8" height="8" viewBox="0 0 8 8" style={{flexShrink:0, marginTop:3}}>
                      <circle cx="4" cy="4" r="4" fill="#16a34a" />
                    </svg>
                    <div className="dr-factor-content">
                      <span className="dr-factor-label">{f.label}</span>
                      <span className="dr-factor-value">{f.value}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Recommendation */}
          {exp.recommendation && (
            <div className="dr-recommendation">
              <div className="dr-rec-title">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none">
                  <path d="M9 21h6M12 3a7 7 0 0 1 4 12.7V17H8v-1.3A7 7 0 0 1 12 3z"
                    stroke="#4a90d9" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round"/>
                  <line x1="8" y1="19" x2="16" y2="19" stroke="#4a90d9" strokeWidth="2" strokeLinecap="round"/>
                </svg>
                Clinical Recommendation
              </div>
              <div className="dr-rec-text">{exp.recommendation}</div>
            </div>
          )}

        </div>
      )}
    </div>
  );
}