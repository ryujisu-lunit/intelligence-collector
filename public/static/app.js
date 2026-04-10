const page = document.body.dataset.page;

if (page === "home") {
  initHomePage();
}

if (page === "detail") {
  initDetailPage();
}

function initHomePage() {
  const form = document.getElementById("search-form");
  const status = document.getElementById("status");
  const submitButton = document.getElementById("submit-button");
  primeDateInputs();

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    submitButton.disabled = true;
    status.textContent = "검색 중입니다. 논문과 기사 카드를 만들고 있어요.";

    const payload = {
      query: document.getElementById("query").value.trim(),
      start_date: document.getElementById("start_date").value,
      end_date: document.getElementById("end_date").value,
      max_papers: Number(document.getElementById("max_papers").value),
      max_news: Number(document.getElementById("max_news").value),
    };

    try {
      const response = await fetch("/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
      if (!response.ok) {
        throw new Error("검색 결과를 가져오지 못했습니다.");
      }
      const data = await response.json();
      renderSection("papers-grid", "papers-count", data.papers, "논문");
      renderSection("news-grid", "news-count", data.news, "기사");
      const rangeText = formatRange(data.start_date || payload.start_date, data.end_date || payload.end_date);
      status.textContent = `${data.generated_at} 기준, ${rangeText} 범위로 카드가 생성되었습니다.`;
    } catch (error) {
      status.textContent = error.message;
    } finally {
      submitButton.disabled = false;
    }
  });
}

function primeDateInputs() {
  const startInput = document.getElementById("start_date");
  const endInput = document.getElementById("end_date");
  if (startInput.value && endInput.value) {
    return;
  }
  const today = new Date();
  const start = new Date(today);
  start.setDate(today.getDate() - 6);
  endInput.value = toIsoDate(today);
  startInput.value = toIsoDate(start);
}

function toIsoDate(date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, "0");
  const day = String(date.getDate()).padStart(2, "0");
  return `${year}-${month}-${day}`;
}

function formatRange(startDate, endDate) {
  if (!startDate && !endDate) {
    return "기본 기간";
  }
  return `${startDate || "미설정"} ~ ${endDate || "미설정"}`;
}

function renderSection(gridId, countId, items, label) {
  const grid = document.getElementById(gridId);
  const count = document.getElementById(countId);
  grid.innerHTML = "";
  count.textContent = `${items.length} cards`;

  if (!items.length) {
    grid.classList.add("empty-state");
    grid.innerHTML = `<div class="empty-card">조건에 맞는 ${label} 결과가 없습니다.</div>`;
    return;
  }

  grid.classList.remove("empty-state");
  const template = document.getElementById("card-template");

  items.forEach((item) => {
    const node = template.content.cloneNode(true);
    node.querySelector(".card-source").textContent = item.source;
    node.querySelector(".card-date").textContent = item.published_at;
    node.querySelector(".card-title").textContent = item.title;
    node.querySelector(".card-message").textContent = item.card_message;
    node.querySelector(".card-type").textContent = label;
    node.querySelector(".detail-link").addEventListener("click", () => {
      window.open(`/detail/${item.id}`, "_blank", "noopener,noreferrer");
    });
    grid.appendChild(node);
  });
}

async function initDetailPage() {
  const itemId = window.location.pathname.split("/").filter(Boolean).pop();
  try {
    const response = await fetch(`/api/items/${itemId}`);
    if (!response.ok) {
      throw new Error("상세 정보를 찾을 수 없습니다.");
    }
    const item = await response.json();
    document.title = `${item.title} | Intelligence Collector`;
    document.getElementById("detail-type").textContent = item.type === "paper" ? "Paper Detail" : "News Detail";
    document.getElementById("detail-title").textContent = item.title;
    document.getElementById("detail-source").textContent = item.source;
    document.getElementById("detail-date").textContent = item.published_at;
    document.getElementById("detail-abstract").textContent = item.abstract_or_snippet || "원문 요약을 가져오지 못했습니다.";
    document.getElementById("detail-authors").textContent = item.authors.length ? `Authors: ${item.authors.join(", ")}` : "Authors: 정보 없음";
    const url = document.getElementById("detail-url");
    url.href = item.url;
    wireLanguageToggle(item);
    wireNotebookLmButtons(item);
  } catch (error) {
    document.getElementById("detail-title").textContent = error.message;
  }
}

function wireLanguageToggle(item) {
  const enButton = document.getElementById("lang-en");
  const koButton = document.getElementById("lang-ko");
  if (!enButton || !koButton) {
    return;
  }

  const renderLanguage = (lang) => {
    const isKorean = lang === "ko";
    document.getElementById("detail-message").textContent = isKorean
      ? (item.why_it_matters_ko || item.why_it_matters || item.card_message)
      : (item.why_it_matters || item.card_message);
    document.getElementById("detail-summary").textContent = isKorean
      ? (item.summary_ko || item.summary || "요약이 없습니다.")
      : (item.summary || "요약이 없습니다.");
    enButton.classList.toggle("active", !isKorean);
    koButton.classList.toggle("active", isKorean);
  };

  enButton.addEventListener("click", () => renderLanguage("en"));
  koButton.addEventListener("click", () => renderLanguage("ko"));
  renderLanguage("en");
}

function wireNotebookLmButtons(item) {
  const copyButton = document.getElementById("copy-source-button");
  const openButton = document.getElementById("notebooklm-open-button");
  const slidesButton = document.getElementById("notebooklm-slides-button");
  const audioButton = document.getElementById("notebooklm-audio-button");
  const status = document.getElementById("detail-action-status");
  if (!copyButton || !openButton || !slidesButton || !audioButton || !status) {
    return;
  }

  copyButton.addEventListener("click", async () => {
    await copyTextWithStatus({
      text: item.url,
      successMessage: "원문 링크를 클립보드에 복사했습니다.",
      fallbackMessage: "자동 복사에 실패했습니다. 아래 원문 열기 링크를 직접 복사해 주세요.",
      statusElement: status,
    });
  });

  openButton.addEventListener("click", async () => {
    await openNotebookLmWithClipboard({
      text: item.url,
      successMessage: "원문 링크를 복사했고 NotebookLM을 새 창에서 열었습니다.",
      fallbackMessage: "NotebookLM은 열렸지만 자동 복사에 실패했습니다. 원문 열기 링크를 직접 복사해 주세요.",
      statusElement: status,
    });
  });

  slidesButton.addEventListener("click", async () => {
    await openNotebookLmWithClipboard({
      text: buildSlidesPrompt(item),
      successMessage: "슬라이드자료용 프롬프트와 링크를 복사했고 NotebookLM을 새 창에서 열었습니다.",
      fallbackMessage: "NotebookLM은 열렸지만 자동 복사에 실패했습니다. 슬라이드용 프롬프트를 다시 시도해 주세요.",
      statusElement: status,
    });
  });

  audioButton.addEventListener("click", async () => {
    await openNotebookLmWithClipboard({
      text: buildAudioPrompt(item),
      successMessage: "오디오 오버뷰용 프롬프트와 링크를 복사했고 NotebookLM을 새 창에서 열었습니다.",
      fallbackMessage: "NotebookLM은 열렸지만 자동 복사에 실패했습니다. 오디오용 프롬프트를 다시 시도해 주세요.",
      statusElement: status,
    });
  });
}

async function openNotebookLmWithClipboard({ text, successMessage, fallbackMessage, statusElement }) {
  openExternalLink("https://notebooklm.google.com/");
  try {
    await copyToClipboard(text);
    statusElement.textContent = successMessage;
  } catch (error) {
    statusElement.textContent = `${fallbackMessage} 아래 창에서 직접 복사해 주세요.`;
    window.prompt("복사할 내용을 확인하고 복사하세요.", text);
  }
}

async function copyTextWithStatus({ text, successMessage, fallbackMessage, statusElement }) {
  try {
    await copyToClipboard(text);
    statusElement.textContent = successMessage;
  } catch (error) {
    statusElement.textContent = `${fallbackMessage} 아래 창에서 직접 복사해 주세요.`;
    window.prompt("복사할 내용을 확인하고 복사하세요.", text);
  }
}

function openExternalLink(url) {
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.target = "_blank";
  anchor.rel = "noopener noreferrer";
  document.body.appendChild(anchor);
  anchor.click();
  anchor.remove();
}

async function copyToClipboard(text) {
  if (navigator.clipboard && window.isSecureContext) {
    await navigator.clipboard.writeText(text);
    return;
  }

  const textArea = document.createElement("textarea");
  textArea.value = text;
  textArea.setAttribute("readonly", "");
  textArea.style.position = "fixed";
  textArea.style.top = "-9999px";
  textArea.style.left = "-9999px";
  document.body.appendChild(textArea);
  textArea.focus();
  textArea.select();

  const copied = document.execCommand("copy");
  textArea.remove();

  if (!copied) {
    throw new Error("copy failed");
  }
}

function buildSlidesPrompt(item) {
  return [
    "NotebookLM 작업 요청",
    "",
    "아래 링크를 기반으로 PM용 슬라이드 자료 초안을 만들어줘.",
    "형식:",
    "- 6~8장 분량",
    "- 각 슬라이드 제목과 3개 이하 핵심 bullet",
    "- 마지막 장에는 Why it matters / PM implication 포함",
    "",
    `제목: ${item.title}`,
    `소스: ${item.source}`,
    `날짜: ${item.published_at}`,
    `링크: ${item.url}`,
    "",
    "강조 포인트:",
    "- 핵심 메시지를 먼저",
    "- 제품 전략, 시장 시사점, 리스크를 분리",
    "- 불필요한 학술적 세부 설명은 줄이기",
  ].join("\n");
}

function buildAudioPrompt(item) {
  return [
    "NotebookLM 작업 요청",
    "",
    "아래 링크를 기반으로 3~5분 길이의 오디오 오버뷰용 스크립트를 만들어줘.",
    "형식:",
    "- 자연스러운 briefing tone",
    "- 핵심 포인트 3개",
    "- 마지막에 PM 관점의 implication 정리",
    "",
    `제목: ${item.title}`,
    `소스: ${item.source}`,
    `날짜: ${item.published_at}`,
    `링크: ${item.url}`,
    "",
    "강조 포인트:",
    "- 한 번에 듣고 이해할 수 있게 간결하게",
    "- 왜 중요한지 먼저 설명",
    "- 과장 없이 actionable insight 중심으로",
  ].join("\n");
}
