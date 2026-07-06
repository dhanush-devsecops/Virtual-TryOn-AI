const API_BASE = "http://localhost:5000";

// ---------------- Tabs ----------------
document.querySelectorAll(".tab-btn").forEach((btn) => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
    document.querySelectorAll(".panel").forEach((p) => p.classList.remove("active"));
    btn.classList.add("active");
    document.getElementById(`panel-${btn.dataset.tab}`).classList.add("active");
  });
});

// ---------------- Upload previews ----------------
function wireUpload(inputId, previewId) {
  const input = document.getElementById(inputId);
  const preview = document.getElementById(previewId);
  input.addEventListener("change", () => {
    if (input.files && input.files[0]) {
      preview.src = URL.createObjectURL(input.files[0]);
      preview.style.display = "block";
    }
  });
}
wireUpload("facePhoto", "facePreview");
wireUpload("handPhoto", "handPreview");
wireUpload("bodyPhoto", "bodyPreview");

// ---------------- Catalogue loading ----------------
let selectedJewelleryId = null;
let selectedClothingId = null;

async function loadCatalogue(endpoint, gridId, onSelect) {
  const grid = document.getElementById(gridId);
  grid.innerHTML = "Loading Studio Inventory...";
  try {
    const res = await fetch(`${API_BASE}${endpoint}`);
    const items = await res.json();
    grid.innerHTML = "";
    items.forEach((item) => {
      const el = document.createElement("div");
      el.className = "item-card";
      el.dataset.id = item.id;
      el.innerHTML = `
        <img src="${API_BASE}/${item.image}" alt="${item.name}" />
        <div class="name">${item.name}</div>
        <div class="type-tag">${item.type}</div>
      `;
      el.addEventListener("click", () => {
        grid.querySelectorAll(".item-card").forEach((c) => c.classList.remove("selected"));
        el.classList.add("selected");
        onSelect(item.id);
      });
      grid.appendChild(el);
    });
  } catch (e) {
    grid.innerHTML = `<div class="error-box">Failed to load catalogue inventory. Verify backend environment status at ${API_BASE}.</div>`;
  }
}

loadCatalogue("/api/jewellery", "jewelleryGrid", (id) => (selectedJewelleryId = id));
loadCatalogue("/api/clothing", "clothingGrid", (id) => (selectedClothingId = id));

// ---------------- Try-On actions ----------------
function renderResult(containerId, data) {
  const container = document.getElementById(containerId);
  let videoHtml = "";
  if (data.video_url) {
    videoHtml = `
      <div>
        <h4>Generated Video Asset</h4>
        <video src="${API_BASE}${data.video_url}" controls autoplay loop muted></video>
        <div class="video-source-tag">Engine: ${data.video_source.toUpperCase()}</div>
      </div>`;
  } else {
    videoHtml = `<div><h4>Video Asset</h4><div class="hint" style="background:rgba(0,0,0,0.2); padding:20px; border-radius:8px; text-align:center; border:1px solid var(--border-color);">Cinematic frame rendering bypass active.</div></div>`;
  }

  container.innerHTML = `
    <h3>Output Synthesis Realized</h3>
    <div class="result-grid">
      <div>
        <h4>Generated Try-On Framing</h4>
        <img src="${API_BASE}${data.image_url}" alt="Try-on result" />
      </div>
      ${videoHtml}
    </div>
    <details class="prompt-box">
      <summary>Review Pipeline Context Token Instructions</summary>
      <pre>${data.prompt_used}</pre>
    </details>
  `;
}

document.getElementById("tryOnJewelleryBtn").addEventListener("click", async () => {
  const errorDiv = document.getElementById("jewelleryError");
  const resultDiv = document.getElementById("jewelleryResult");
  const loading = document.getElementById("jewelleryLoading");
  errorDiv.innerHTML = "";
  resultDiv.innerHTML = "";

  if (!selectedJewelleryId) {
    errorDiv.innerHTML = `<div class="error-box">Configuration Exception: Please choose an active inventory item before initiating pipeline.</div>`;
    return;
  }

  const facePhoto = document.getElementById("facePhoto").files[0];
  const handPhoto = document.getElementById("handPhoto").files[0];

  if (!facePhoto && !handPhoto) {
    errorDiv.innerHTML = `<div class="error-box">Asset Exception: Missing baseline canvas data. Please upload a profile photo or hand layout map.</div>`;
    return;
  }

  const formData = new FormData();
  formData.append("item_id", selectedJewelleryId);
  if (facePhoto) formData.append("face_photo", facePhoto);
  if (handPhoto) formData.append("hand_photo", handPhoto);

  loading.classList.add("active");
  document.getElementById("tryOnJewelleryBtn").disabled = true;

  try {
    const res = await fetch(`${API_BASE}/api/tryon/jewellery`, { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Unknown processing malfunction.");
    renderResult("jewelleryResult", data);
  } catch (e) {
    errorDiv.innerHTML = `<div class="error-box">Pipeline Failure: ${e.message}</div>`;
  } finally {
    loading.classList.remove("active");
    document.getElementById("tryOnJewelleryBtn").disabled = false;
  }
});

document.getElementById("tryOnClothingBtn").addEventListener("click", async () => {
  const errorDiv = document.getElementById("clothingError");
  const resultDiv = document.getElementById("clothingResult");
  const loading = document.getElementById("clothingLoading");
  errorDiv.innerHTML = "";
  resultDiv.innerHTML = "";

  if (!selectedClothingId) {
    errorDiv.innerHTML = `<div class="error-box">Configuration Exception: Please choose an active inventory item before initiating pipeline.</div>`;
    return;
  }

  const bodyPhoto = document.getElementById("bodyPhoto").files[0];
  if (!bodyPhoto) {
    errorDiv.innerHTML = `<div class="error-box">Asset Exception: Missing baseline structural map. Full-body target silhouette upload is required.</div>`;
    return;
  }

  const formData = new FormData();
  formData.append("item_id", selectedClothingId);
  formData.append("body_photo", bodyPhoto);

  loading.classList.add("active");
  document.getElementById("tryOnClothingBtn").disabled = true;

  try {
    const res = await fetch(`${API_BASE}/api/tryon/clothing`, { method: "POST", body: formData });
    const data = await res.json();
    if (!res.ok) throw new Error(data.error || "Unknown processing malfunction.");
    renderResult("clothingResult", data);
  } catch (e) {
    errorDiv.innerHTML = `<div class="error-box">Pipeline Failure: ${e.message}</div>`;
  } finally {
    loading.classList.remove("active");
    document.getElementById("tryOnClothingBtn").disabled = false;
  }
});