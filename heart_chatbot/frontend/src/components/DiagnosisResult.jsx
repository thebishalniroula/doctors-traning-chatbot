import React from "react";
import { CheckIcon, CrossIcon, CloseIcon } from "./Icons";

export default function DiagnosisResult({ result, onDismiss }) {
  const { actual, confidence, correct } = result;
  return (
    <div className={"diagnosis-result " + (correct ? "correct" : "incorrect")}>
      <div className="diagnosis-result-header">
        {correct ? <CheckIcon size={20} /> : <CrossIcon size={20} />}
        <span className="diagnosis-result-title">
          {correct ? "Correct Diagnosis!" : "Incorrect Diagnosis"}
        </span>
        <button className="dismiss-btn" onClick={onDismiss}>
          <CloseIcon size={14} color="#94a3b8" />
        </button>
      </div>
      <div className="diagnosis-result-body">
        <div className="diagnosis-row">
          <span className="diagnosis-label">Model Verdict:</span>
          <span className={"diagnosis-value " + (actual === "Heart Disease" ? "text-red" : "text-green")}>
            {actual}
          </span>
        </div>
        <div className="diagnosis-row">
          <span className="diagnosis-label">Confidence:</span>
          <span className="diagnosis-value">{confidence}%</span>
        </div>
        {!correct && (
          <div className="diagnosis-hint">
            The Random Forest model classified this patient as <strong>{actual}</strong> with {confidence}% confidence.
          </div>
        )}
      </div>
    </div>
  );
}