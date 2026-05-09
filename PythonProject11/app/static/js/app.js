const form = document.getElementById("analyze-form");
const logText = document.getElementById("log-text");
const submitButton = document.getElementById("submit-button");
const clearButton = document.getElementById("clear-button");
const fileInput = document.getElementById("file-input");
const emptyState = document.getElementById("empty-state");
const errorMessage = document.getElementById("error-message");
const markdownResult = document.getElementById("markdown-result");
const rawMarkdown = document.getElementById("raw-markdown");
const jobStatusText = document.getElementById("job-status-text");
const requestStatus = document.getElementById("request-status");

const LONG_LOG_THRESHOLD = 8000;
const POLL_INTERVAL_MS = 2500;
let currentTaskId = null;
let pollingTimer = null;

function setLoadingState(isLoading) {
  submitButton.disabled = isLoading;
  submitButton.textContent = isLoading ? "分析中" : "开始分析";
  if (!isLoading) {
    requestStatus.textContent = "";
  }
}

function showError(message) {
  errorMessage.textContent = message;
  errorMessage.style.display = "block";
}

function clearError() {
  errorMessage.textContent = "";
  errorMessage.style.display = "none";
}

function resetResult() {
  emptyState.classList.remove("hidden");
  markdownResult.innerHTML = "";
  rawMarkdown.textContent = "";
  jobStatusText.textContent = "等待提交任务";
}

function stopPolling() {
  if (pollingTimer) {
    window.clearTimeout(pollingTimer);
    pollingTimer = null;
  }
}

function scheduleNextPoll() {
  pollingTimer = window.setTimeout(pollJobStatus, POLL_INTERVAL_MS);
}

function renderResult(result) {
  emptyState.classList.add("hidden");
  markdownResult.innerHTML = result.result_html || "<p>无结果</p>";
  rawMarkdown.textContent = result.result_markdown || "";
}

async function pollJobStatus() {
  try {
    const response = await fetch(`/api/v1/analyze/jobs/${currentTaskId}`);
    const payload = await response.json();
    if (!response.ok) {
      throw new Error("查询任务状态失败");
    }

    jobStatusText.textContent = `当前任务状态：${payload.status}`;

    if (payload.status === "pending" || payload.status === "running") {
      requestStatus.textContent = "日志已完整提交，正在等待本地模型返回 Markdown 结果。";
      scheduleNextPoll();
      return;
    }

    stopPolling();
    setLoadingState(false);

    if (payload.status === "succeeded") {
      requestStatus.textContent = "分析完成。";
      renderResult(payload);
      return;
    }

    const error = payload.error || {};
    showError(`${error.code || "FAILED"}: ${error.message || "分析失败"}`);
    requestStatus.textContent = "分析失败。";
  } catch (error) {
    stopPolling();
    setLoadingState(false);
    showError(error instanceof Error ? error.message : "请求失败，请稍后重试");
  }
}

async function submitAnalyze(event) {
  event.preventDefault();
  clearError();
  stopPolling();

  const value = logText.value.trim();
  if (!value) {
    showError("请输入日志内容");
    return;
  }

  setLoadingState(true);
  jobStatusText.textContent = "正在提交任务";
  if (value.length > LONG_LOG_THRESHOLD) {
    requestStatus.textContent = "日志较长，已按原文完整提交，分析时间可能较长。";
  } else {
    requestStatus.textContent = "正在提交任务。";
  }

  try {
    const response = await fetch("/api/v1/analyze/jobs", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ log_text: value }),
    });

    const payload = await response.json();
    if (!response.ok || !payload.task_id) {
      throw new Error(payload.error?.message || "任务提交失败");
    }

    currentTaskId = payload.task_id;
    emptyState.classList.add("hidden");
    markdownResult.innerHTML = "<p>任务已提交，正在等待模型返回 Markdown 结果。</p>";
    rawMarkdown.textContent = "";
    jobStatusText.textContent = `当前任务状态：${payload.status}`;
    requestStatus.textContent = "任务已提交，页面会持续轮询任务状态。";
    scheduleNextPoll();
  } catch (error) {
    showError(error instanceof Error ? error.message : "请求失败，请稍后重试");
    setLoadingState(false);
  }
}

function handleFileSelect(event) {
  clearError();
  const [file] = event.target.files || [];
  if (!file) {
    return;
  }

  const fileName = file.name.toLowerCase();
  if (!(fileName.endsWith(".txt") || fileName.endsWith(".log"))) {
    showError("仅支持 .txt 或 .log 文件");
    fileInput.value = "";
    return;
  }

  const reader = new FileReader();
  reader.onload = () => {
    logText.value = typeof reader.result === "string" ? reader.result : "";
  };
  reader.onerror = () => {
    showError("文件读取失败，请改用粘贴方式");
  };
  reader.readAsText(file, "utf-8");
}

function clearAll() {
  stopPolling();
  currentTaskId = null;
  clearError();
  logText.value = "";
  fileInput.value = "";
  requestStatus.textContent = "";
  resetResult();
  setLoadingState(false);
}

form.addEventListener("submit", submitAnalyze);
fileInput.addEventListener("change", handleFileSelect);
clearButton.addEventListener("click", clearAll);
