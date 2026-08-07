const form = document.getElementById("uploadForm");
const input = document.getElementById("fileInput");
const bar = document.getElementById("progress");
const dropzone = document.getElementById("dropzone");
const CHUNK_SIZE = 5 * 1024 * 1024;

async function uploadInChunks(file) {
  const uploadId = crypto.randomUUID();
  const total = Math.ceil(file.size / CHUNK_SIZE);
  const csrf = form.querySelector('[name="csrf_token"]').value;
  const folderId = form.querySelector('[name="folder_id"]').value;
  for (let index = 0; index < total; index++) {
    const data = new FormData();
    data.append("chunk", file.slice(index * CHUNK_SIZE, Math.min(file.size, (index + 1) * CHUNK_SIZE)));
    data.append("upload_id", uploadId);
    data.append("filename", file.name);
    data.append("index", index);
    data.append("total", total);
    data.append("folder_id", folderId);
    const response = await fetch("/chunk-upload", { method: "POST", headers: {"X-CSRFToken": csrf}, body: data });
    if (!response.ok) throw new Error("Upload failed");
    const payload = await response.json();
    bar.value = Math.round(((index + 1) / total) * 100);
    if (payload.complete) window.location = payload.redirect;
  }
}

if (form) {
  form.addEventListener("submit", event => {
    const file = input.files[0];
    if (file && file.size > CHUNK_SIZE) { event.preventDefault(); uploadInChunks(file).catch(error => alert(error.message)); }
  });
  ["dragenter", "dragover"].forEach(name => dropzone.addEventListener(name, event => { event.preventDefault(); dropzone.classList.add("hover"); }));
  ["dragleave", "drop"].forEach(name => dropzone.addEventListener(name, event => { event.preventDefault(); dropzone.classList.remove("hover"); }));
  dropzone.addEventListener("drop", event => { input.files = event.dataTransfer.files; });
}
