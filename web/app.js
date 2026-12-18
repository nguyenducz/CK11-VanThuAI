// Giao diện một trang cho CK11. Danh tính demo gửi qua tiêu đề X-Nguoi-Dung.
const $ = (id) => document.getElementById(id);
const nguoi = () => $("nguoi").value;
const NHAN = { du_thao: "Dự thảo", cho_kiem_soat: "Chờ kiểm soát", cho_lanh_dao: "Chờ lãnh đạo", da_chap_thuan: "Đã chấp thuận" };
const LOAI = { quyet_dinh: "Quyết định", thong_bao: "Thông báo", to_trinh: "Tờ trình", ke_hoach: "Kế hoạch" };
const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

async function api(duong, opt = {}) {
  const r = await fetch(duong, { ...opt, headers: { "X-Nguoi-Dung": nguoi(), ...(opt.body && !(opt.body instanceof FormData) ? { "Content-Type": "application/json" } : {}) } });
  const kq = r.headers.get("content-type")?.includes("json") ? await r.json() : await r.blob();
  if (!r.ok) throw new Error(kq.detail ? (typeof kq.detail === "string" ? kq.detail : JSON.stringify(kq.detail)) : r.status);
  return kq;
}
const gui = (duong, du_lieu) => api(duong, { method: "POST", body: JSON.stringify(du_lieu) });
const loi = (o, e) => (o.innerHTML = `<div class="hop loi">Lỗi: ${esc(e.message)}</div>`);

document.querySelectorAll("nav button").forEach((b) => b.onclick = () => {
  document.querySelectorAll("nav button").forEach((x) => x.classList.toggle("chon", x === b));
  document.querySelectorAll("main section").forEach((s) => (s.hidden = s.id !== b.dataset.tab));
  if (b.dataset.tab === "duyet") taiDuyet();
  if (b.dataset.tab === "so") taiSo();
});

$("nut-kiem-tra").onclick = async () => {
  const o = $("kq-kiem-tra"), f = $("tep").files[0];
  if (!f) return (o.textContent = "Chọn một tệp .docx.");
  const fd = new FormData(); fd.append("tep", f);
  try {
    const r = await api("/api/kiem-tra", { method: "POST", body: fd });
    o.innerHTML = `<div class="hop"><p class="${r.dat ? "dat" : "loi"}">${r.dat ? "Không phát hiện lỗi trong phạm vi kiểm tự động" : r.so_loi + " lỗi"}</p>
      ${r.loi.length ? `<table><tr><th>Mã</th><th>Vị trí</th><th>Mô tả</th><th>Điều khoản</th></tr>${r.loi.map((x) =>
        `<tr><td>${x.ma}</td><td>${esc(x.vi_tri)}</td><td>${esc(x.mo_ta)}</td><td>${esc(x.dieu_khoan)}</td></tr>`).join("")}</table>` : ""}
      <p class="nho">Phạm vi: ${esc(r.pham_vi)}<br>Cần kiểm bằng mắt: ${esc(r.can_kiem_bang_mat)}</p></div>`;
  } catch (e) { loi(o, e); }
};

$("nut-soan").onclick = async () => {
  const o = $("kq-soan");
  try {
    const v = await gui("/api/du-thao", { loai: $("loai").value, trich_yeu: $("trich-yeu").value, ngay: $("ngay").value,
      noi_nhan: $("noi-nhan").value, cac_y: $("cac-y").value.split("\n").filter((x) => x.trim()) });
    o.innerHTML = `<div class="hop dat">Đã tạo dự thảo #${v.id} (${LOAI[v.loai]}). Nội dung: ${v.noi_dung.nguon_noi_dung === "ollama" ? "mô hình diễn đạt lại, người soạn kiểm tra" : "nguyên văn người soạn"}.
      <button class="phu" onclick="taiDocx(${v.id})">Tải .docx</button></div>`;
  } catch (e) { loi(o, e); }
};

async function taiDocx(id) {
  const b = await api(`/api/du-thao/${id}/docx`);
  const a = Object.assign(document.createElement("a"), { href: URL.createObjectURL(b), download: `du_thao_${id}.docx` });
  a.click();
}

const NUT = { nop: "Nộp", duyet: "Duyệt", chap_thuan: "Chấp thuận", tra_lai: "Trả lại" };
async function taiDuyet() {
  try {
    const ds = await api("/api/du-thao");
    $("ds-vb").innerHTML = ds.map((v) => `<tr><td>${v.id}</td><td>${LOAI[v.loai]}</td><td>${esc(v.trich_yeu)}</td><td>${v.nguoi_soan}</td>
      <td>${NHAN[v.trang_thai]}</td><td>${v.so_di ? v.so_di.so + "/" + v.so_di.nam : ""}</td><td>
      ${Object.keys(NUT).map((h) => `<button class="phu" onclick="chuyen(${v.id},'${h}')">${NUT[h]}</button>`).join(" ")}
      ${v.trang_thai === "da_chap_thuan" && !v.so_di ? `<button onclick="capSo(${v.id})">Cấp số đi</button>` : ""}
      <button class="phu" onclick="taiDocx(${v.id})">.docx</button></td></tr>`).join("") || `<tr><td colspan="7">Chưa có văn bản.</td></tr>`;
  } catch (e) { $("ds-vb").innerHTML = `<tr><td colspan="7" class="loi">${esc(e.message)}</td></tr>`; }
}
async function chuyen(id, h) {
  try { const v = await gui(`/api/du-thao/${id}/chuyen`, { hanh_dong: h }); bao(`#${id}: ${NUT[h]} → ${NHAN[v.trang_thai]}`, true); taiDuyet(); }
  catch (e) { bao(`#${id}: ${NUT[h]} bị từ chối — ${e.message}`, false); }
}
async function capSo(id) {
  try { const r = await gui("/api/so/di", { van_ban_id: id }); bao(`#${id}: đã cấp số đi ${r.ky_hieu}`, true); taiDuyet(); }
  catch (e) { bao(`#${id}: cấp số bị từ chối — ${e.message}`, false); }
}

function bao(chu, dat) { const o = $("tb-duyet"); o.textContent = chu; o.className = "hop " + (dat ? "dat" : "loi"); }

async function taiSo() {
  try {
    const ds = await api("/api/so");
    $("ds-so").innerHTML = ds.map((s) => `<tr><td>${s.nam}</td><td>${s.chieu === "di" ? "Đi" : "Đến"}</td><td>${String(s.so).padStart(2, "0")}</td>
      <td>${esc(s.trich_yeu)}</td><td>${esc(s.chieu === "di" ? "VB #" + s.van_ban_id : s.co_quan_gui + " · " + s.so_ky_hieu_goc)}</td><td>${s.nguoi_ghi}</td></tr>`).join("")
      || `<tr><td colspan="6">Sổ trống.</td></tr>`;
  } catch (e) { $("ds-so").innerHTML = `<tr><td colspan="6" class="loi">${esc(e.message)}</td></tr>`; }
}
$("nut-tai-duyet").onclick = taiDuyet;
$("nut-tai-so").onclick = taiSo;
$("nut-den").onclick = async () => {
  try {
    await gui("/api/so/den", { co_quan_gui: $("den-co-quan").value, so_ky_hieu_goc: $("den-so").value,
      ngay_den: new Date().toISOString().slice(0, 10), trich_yeu: $("den-trich-yeu").value });
    taiSo();
  } catch (e) { $("kq-nhac").textContent = e.message; }
};
$("nut-nhac").onclick = async () => {
  try { const r = await gui("/api/nhac-viec", {}); $("kq-nhac").textContent = `Mới: ${r.moi.nhac} nhắc, ${r.moi.ngoai_le} ngoại lệ.`; }
  catch (e) { $("kq-nhac").textContent = e.message; }
};

$("nut-hoi").onclick = async () => {
  const o = $("kq-hoi");
  try {
    const r = await gui("/api/hoi", { cau_hoi: $("cau-hoi").value });
    o.innerHTML = `<div class="hop"><p>${esc(r.tra_loi)}</p>
      ${r.canh_bao.map((c) => `<p class="loi">⚠ ${esc(c)}</p>`).join("")}
      <p class="nho">Trích dẫn: ${esc(r.trich_dan.join(", ") || "không")} · ngưỡng ${r.nguong} · chế độ ${r.che_do}</p></div>`;
  } catch (e) { loi(o, e); }
};

$("nut-gui").onclick = async () => {
  const o = $("kq-tro-ly");
  try {
    const r = await gui("/api/agent", { tin_nhan: $("tin-nhan").value });
    const hd = r.hanh_dong_cho;
    o.innerHTML = `<div class="hop"><p>${esc(r.tra_loi)}</p>${hd ? `<div class="hop xac-nhan"><p><b>${esc(hd.cau_xac_nhan)}</b></p>
      <button onclick="xacNhan('${hd.token}', true)">Đồng ý</button> <button class="phu" onclick="xacNhan('${hd.token}', false)">Từ chối</button>
      <p class="nho">Mã xác nhận gắn với ${nguoi()}, hết hạn sau 5 phút, dùng một lần.</p></div>` : ""}</div>`;
  } catch (e) { loi(o, e); }
};
async function xacNhan(token, dong_y) {
  const r = await gui("/api/agent/xac-nhan", { token, dong_y });
  $("kq-tro-ly").innerHTML = `<div class="hop ${r.loi ? "loi" : "dat"}">${r.loi ? esc(r.loi) : `Đã tạo/nộp văn bản #${r.van_ban.id} — ${NHAN[r.van_ban.trang_thai]}`}</div>`;
}

(async () => {
  $("ngay").value = new Date().toISOString().slice(0, 10);
  const ds = await fetch("/api/nguoi-dung").then((r) => r.json());
  $("nguoi").innerHTML = ds.map((n) => `<option value="${n.ma}">${n.ma} · ${esc(n.vai_tro)}</option>`).join("");
  const s = await fetch("/api/suc-khoe").then((r) => r.json());
  $("che-do").textContent = s.llm === "ollama" ? "Mô hình: Ollama" : "Chế độ offline (không cần mô hình)";
})();
