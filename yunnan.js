/* ข้อมูลขารถไฟ — เวลาเปิดจองเป็นเวลาไทย (+07:00) */
const CLASS1_AC = "ชั้น 1 เท่านั้น A+C · ถ้าเต็มหยุดและแจ้ง ไม่ลดเป็นชั้น 2";
const CLASS1_DF = "ชั้น 1 เท่านั้น D+F · ถ้าเต็มหยุดและแจ้ง ไม่ลดเป็นชั้น 2";
const MIXED = "ชั้น 1 A+C ก่อน → ยอมชั้น 2 เฉพาะ D+F → ถ้าหมดทั้งสองชั้นหยุดและแจ้ง";
const LEGS = [
  { n: 1, route: "คุนหมิง → ลี่เจียง", cn: "昆明 → 丽江", travel: "26 ธ.ค. 2026",
    open: "2026-12-12T13:30:00+07:00", login: "12 ธ.ค. 13:20", rule: CLASS1_AC,
    trains: [["C86","หลัก","10:15","13:44"],["C454","สำรอง","10:29","14:43"]] },
  { n: 2, route: "ลี่เจียง → แชงกรีล่า", cn: "丽江 → 香格里拉", travel: "29 ธ.ค. 2026",
    open: "2026-12-15T15:15:00+07:00", login: "15 ธ.ค. 15:05", rule: MIXED,
    trains: [["C441","หลัก","07:50","09:25"],["C989","สำรอง","07:30","08:54"],["C985","สำรอง","09:41","11:22"],["C987","สำรอง","12:05","13:18"]] },
  { n: 3, route: "แชงกรีล่า → ลี่เจียง", cn: "香格里拉 → 丽江", travel: "29 ธ.ค. 2026",
    open: "2026-12-15T14:00:00+07:00", login: "15 ธ.ค. 13:50", rule: MIXED,
    trains: [["C88","หลัก","17:25","18:35"],["C442","สำรอง","19:02","20:15"],["C374","สำรอง","15:25","16:48"],["C988","สำรอง","15:01","16:14"]] },
  { n: 4, route: "ลี่เจียง → คุนหมิง", cn: "丽江 → 昆明", travel: "30 ธ.ค. 2026",
    open: "2026-12-16T15:15:00+07:00", login: "16 ธ.ค. 15:05", rule: CLASS1_DF,
    trains: [["C396","หลัก","09:09","13:45"],["C644","สำรอง","08:39","12:50"],["C640","สำรอง","11:32","16:03"],["C456","สำรอง","13:01","17:01"]] },
];

const fmt = ms => {
  const s = Math.floor(ms / 1000), d = Math.floor(s / 86400), h = Math.floor(s % 86400 / 3600),
        m = Math.floor(s % 3600 / 60), x = s % 60, p = v => String(v).padStart(2, "0");
  return (d ? d + " วัน " : "") + `${p(h)}:${p(m)}:${p(x)}`;
};
const openStr = iso => new Date(iso).toLocaleString("th-TH", { timeZone: "Asia/Bangkok", day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" }) + " น.";

const legsEl = document.getElementById("legs");
legsEl.innerHTML = LEGS.map(l => `
  <article class="leg" data-n="${l.n}">
    <div class="leg-head"><span class="badge">ขา ${l.n}</span><h3>${l.route}</h3><span class="cn">${l.cn}</span></div>
    <p class="meta">เดินทาง <b>${l.travel}</b> · เปิดจอง <b>${openStr(l.open)}</b> (ไทย) · ล็อกอิน/ยิง ${l.login}</p>
    <p class="cd" id="cd${l.n}"></p>
    <p class="rule">${l.rule}</p>
    <ul class="trains">${l.trains.map(t => `<li class="${t[1] === "หลัก" ? "main" : ""}"><b>${t[0]}</b> <i>${t[1]}</i> ${t[2]}→${t[3]}</li>`).join("")}</ul>
  </article>`).join("");

function tick() {
  const now = Date.now();
  let next = null;
  for (const l of LEGS) {
    const t = new Date(l.open).getTime(), el = document.getElementById("cd" + l.n), card = el.closest(".leg");
    if (t > now) { el.textContent = "เปิดจองในอีก " + fmt(t - now); card.classList.remove("done"); if (!next || t < next.t) next = { t, l }; }
    else { el.textContent = "เปิดจองแล้ว"; card.classList.add("done"); }
  }
  document.getElementById("next").textContent = next
    ? `ถัดไป: ขา ${next.l.n} ${next.l.route} — อีก ${fmt(next.t - now)}`
    : "เปิดจองครบทั้ง 4 ขาแล้ว";
}
tick(); setInterval(tick, 1000);
