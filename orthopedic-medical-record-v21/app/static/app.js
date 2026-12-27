const $ = (id) => document.getElementById(id);
let recorder = null, chunks = [], recordedBlob = null;

function status(message, kind="") {
  $("status").textContent = message;
  $("status").className = "hint " + kind;
}
$("recordBtn").onclick = async () => {
  try {
    const stream = await navigator.mediaDevices.getUserMedia({audio:true});
    chunks = [];
    recorder = new MediaRecorder(stream);
    recorder.ondataavailable = e => { if (e.data.size) chunks.push(e.data); };
    recorder.onstop = () => {
      recordedBlob = new Blob(chunks, {type: recorder.mimeType || "audio/webm"});
      $("recordState").textContent = "录音完成，可点击“上传并转写”";
      stream.getTracks().forEach(t => t.stop());
    };
    recorder.start();
    $("recordBtn").disabled = true;
    $("stopBtn").disabled = false;
    $("recordState").textContent = "正在录音……";
  } catch (e) { alert("无法启动录音，请检查麦克风权限，并使用 HTTPS 页面。"); }
};
$("stopBtn").onclick = () => {
  if (recorder && recorder.state !== "inactive") recorder.stop();
  $("recordBtn").disabled = false;
  $("stopBtn").disabled = true;
};
$("transcribeBtn").onclick = async () => {
  const file = $("audioFile").files[0];
  const blob = file || recordedBlob;
  if (!blob) return alert("请先录音或选择音频文件。");
  const form = new FormData();
  form.append("audio", blob, file?.name || "ward-round.webm");
  $("transcribeBtn").disabled = true;
  status("正在转写，请稍候……");
  try {
    const res = await fetch("/api/transcribe", {method:"POST", body:form});
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "转写失败");
    $("transcript").value = data.transcript || "";
    status("转写完成。请先核对药名、数值、侧别和医学术语。", "success");
  } catch(e) { status(e.message, "error"); }
  finally { $("transcribeBtn").disabled = false; }
};
$("generateBtn").onclick = async () => {
  const payload = {
    disease:$("disease").value, note_type:$("noteType").value,
    patient:{raw:$("patient").value}, transcript:$("transcript").value,
    exam:$("exam").value, tests:$("tests").value, treatment:$("treatment").value
  };
  $("generateBtn").disabled = true;
  status("正在整理病历草稿……");
  try {
    const res = await fetch("/api/generate", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "生成失败");
    $("draft").value = data.draft || "";
    status("草稿已生成。请医生逐项审核后再使用。", "success");
  } catch(e) { status(e.message, "error"); }
  finally { $("generateBtn").disabled = false; }
};
$("exportBtn").onclick = async () => {
  const content = $("draft").value.trim();
  if (!content) return alert("请先生成或填写病历草稿。");
  try {
    const res = await fetch("/api/export", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({title:$("disease").value+"-"+$("noteType").value,content})});
    if (!res.ok) throw new Error("导出失败");
    const blob = await res.blob();
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a"); a.href=url; a.download="骨科病历草稿.docx"; a.click();
    URL.revokeObjectURL(url);
  } catch(e) { alert(e.message); }
};
$("clearBtn").onclick = () => {
  if (!confirm("清空本页所有录入内容？")) return;
  ["patient","transcript","exam","tests","treatment","draft"].forEach(id => $(id).value = "");
  recordedBlob = null; $("audioFile").value = "";
  $("recordState").textContent = "尚未录音"; status("已清空。");
};
