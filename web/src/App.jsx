import { useState, useEffect } from "react";

const DAYS = ["ראשון", "שני", "שלישי", "רביעי", "חמישי"];
const HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const SCALE = 1.2;
const Field = "input";
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
function loadSaved() {
  try {
    return JSON.parse(localStorage.getItem("choices")) ?? {};
  } catch {
    return {};
  }
}

const SAVED = loadSaved();


const SEMESTERS = {
  "1": { start: "2026-10-11", end: "2027-01-15" },
  "2": { start: "2027-03-07", end: "2027-06-29" },
};

function pad(number) {
  return String(number).padStart(2, "0");
}

function icsTime(date, minutes) {
  return `${date.getFullYear()}${pad(date.getMonth() + 1)}${pad(date.getDate())}` +
    `T${pad(Math.floor(minutes / 60))}${pad(minutes % 60)}00`;
}

function firstDay(startText, day) {
  const date = new Date(startText + "T00:00:00");
  while (date.getDay() !== day) {
    date.setDate(date.getDate() + 1);
  }
  return date;
}

function clean(text) {
  return String(text).replaceAll(",", "\\,").replaceAll(";", "\\;");
}

function makeIcs(schedule, names, semester) {
  const { start, end } = SEMESTERS[semester];
  const until = end.replaceAll("-", "") + "T235959";
  const lines = ["BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//schedule-optimizer//HE"];
  schedule.forEach((option) => {
    const code = option.id.split("/")[0];
    option.slots.forEach((slot, i) => {
      const date = firstDay(start, slot.day);
      lines.push(
        "BEGIN:VEVENT",
        `UID:${option.id}-${i}@schedule-optimizer`,
        `DTSTAMP:${icsTime(new Date(), 0)}Z`,
        `DTSTART:${icsTime(date, slot.start)}`,
        `DTEND:${icsTime(date, slot.end)}`,
        `RRULE:FREQ=WEEKLY;UNTIL=${until}`,
        `SUMMARY:${clean(names[code] || code)} · ${clean(option.kind)}`,
        `LOCATION:${clean(slot.place)}`,
        "END:VEVENT",
      );
    });
  });
  lines.push("END:VCALENDAR");
  return lines.join("\r\n");
}


function App() {
  const [result, setResult] = useState(null);
  const [current, setCurrent] = useState(0);
  const [courses, setCourses] = useState(SAVED.courses ?? "");
  const [semester, setSemester] = useState(SAVED.semester ?? "1");
  const [daysOff, setDaysOff] = useState(SAVED.daysOff ?? []);
  const [earliest, setEarliest] = useState(SAVED.earliest ?? 8);
  const [latest, setLatest] = useState(SAVED.latest ?? 20);
  const [names, setNames] = useState(SAVED.names ?? {});
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);
  const [blocks, setBlocks] = useState(SAVED.blocks ?? []);
  const [blockDay, setBlockDay] = useState(0);
  const [blockFrom, setBlockFrom] = useState(8);
  const [blockTo, setBlockTo] = useState(10);
  const [loading, setLoading] = useState(false);
  const [updated, setUpdated] = useState(null);

  useEffect(() => {
    fetch(`${API}/updated`)
      .then((response) => response.json())
      .then((data) => setUpdated(data.updated))
      .catch(() => {});
  }, []);
    useEffect(() => {
    const choices = { courses, semester, daysOff, earliest, latest, blocks, names };
    localStorage.setItem("choices", JSON.stringify(choices));
  }, [courses, semester, daysOff, earliest, latest, blocks, names]);

  useEffect(() => {
    courses.split(",").map((c) => c.trim()).forEach((code) => {
      if (code.length === 5 && !(code in names)) {
        fetch(`${API}/course/${code}`)
          .then((response) => response.json())
          .then((data) => setNames((old) => ({ ...old, [code]: data.name || "לא נמצא" })));
      }
    });
  }, [courses]);

  useEffect(() => {
    if (query.length < 2) {
      setSuggestions([]);
      return;
    }
    fetch(`${API}/search?q=${encodeURIComponent(query)}`)
      .then((response) => response.json())
      .then((data) => setSuggestions(Array.isArray(data) ? data : []))
      .catch(() => setSuggestions([]));
  }, [query]);

  function addCourse(course) {
    if (courses.split(",").includes(course.code)) {
      setQuery("");
      return;
    }
    setNames((old) => ({ ...old, [course.code]: course.name }));
    setCourses(courses ? `${courses},${course.code}` : course.code);
    setQuery("");
  }

  function removeCourse(code) {
    const listCodes = courses.split(",");
    const kept = listCodes.filter((c) => c !== code);
    setCourses(kept.join(","));
  }

  function colorFor(code) {
    const listCodes = courses.split(",");
    const index = listCodes.indexOf(code);
    const hue = (index * 137.5) % 360;
    return `hsl(${hue}, 70%, 85%)`;
  }
  function addBlock() {
    if (blockTo <= blockFrom) return;
    setBlocks([...blocks, { day: blockDay, from: blockFrom, to: blockTo }]);
  }

  function removeBlock(index) {
    setBlocks(blocks.filter((b, i) => i !== index));
  }

  function toggleDay(day) {
    if (daysOff.includes(day)) {
      setDaysOff(daysOff.filter((d) => d !== day));
    } else {
      setDaysOff([...daysOff, day]);
    }
  }

  function loadSchedule() {
    setLoading(true);
    const url =
      `${API}/schedule?courses=${courses}&semester=${semester}` +
      `&days_off=${daysOff.join(",")}&earliest=${earliest * 60}&latest=${latest * 60}` +
      `&blocked=${blocks.map((b) => `${b.day}-${b.from * 60}-${b.to * 60}`).join(";")}`;    fetch(url)
      .then((response) => {
        if (!response.ok) throw new Error("server error");
        return response.json();
      })
      .then((data) => {
        setResult(data);
        setCurrent(0);
      })
      .catch(() => setResult({ error: "אין חיבור לשנתון. בדוק שאתה מחובר לרשת של האוניברסיטה ושהשרת רץ." }))
      .finally(() => setLoading(false));
  }

  const form = (
    <div>
      <div className="card">
        <h2>קורסים</h2>
        <div className="row">
          <Field className="field" placeholder="חיפוש קורס לפי שם או מספר" value={query} onChange={(e) => setQuery(e.target.value)} />
          <select value={semester} onChange={(e) => setSemester(e.target.value)}>
            <option value="1">סמסטר א׳</option>
            <option value="2">סמסטר ב׳</option>
          </select>
        </div>
        <ul>
          {suggestions.map((course) => (
            <li key={course.code}>
              <button className="suggestion" onClick={() => addCourse(course)}>{course.code} · {course.name}</button>
            </li>
          ))}
        </ul>
        <div>
          {courses.split(",").map((c) => c.trim()).filter((c) => c !== "").map((code) => (
            <span className="chip" key={code} style={{ background: colorFor(code) }}>
              {names[code] || code}
              <button onClick={() => removeCourse(code)}>✕</button>
            </span>
          ))}
        </div>
      </div>
      <div className="card">
        <h2>העדפות</h2>
        <div className="row">
          העדפה לימי חופש:
          {DAYS.map((name, day) => (
            <button key={day} className={daysOff.includes(day) ? "day on" : "day"} onClick={() => toggleDay(day)}>{name}</button>
          ))}
        </div>
        <div className="row">
          משעה
          <select value={earliest} onChange={(e) => setEarliest(Number(e.target.value))}>
            {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
          </select>
          עד
          <select value={latest} onChange={(e) => setLatest(Number(e.target.value))}>
            {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
          </select>
        </div>
                <div className="row">
          לא לשבץ שיעורים ביום :
          <select value={blockDay} onChange={(e) => setBlockDay(Number(e.target.value))}>
            {DAYS.map((name, day) => <option key={day} value={day}>{name}</option>)}
          </select>
          משעה
          <select value={blockFrom} onChange={(e) => setBlockFrom(Number(e.target.value))}>
            {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
          </select>
          עד
          <select value={blockTo} onChange={(e) => setBlockTo(Number(e.target.value))}>
            {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
          </select>
          <button className="day" onClick={addBlock}>הוספה</button>
        </div>
        <div>
          {blocks.map((b, i) => (
            <span className="chip" key={i} style={{ background: "#e5e7eb" }}>
              {DAYS[b.day]} {b.from}:00 עד {b.to}:00
              <button onClick={() => removeBlock(i)}>✕</button>
            </span>
          ))}
        </div>
      </div>
      <button className="primary" onClick={loadSchedule} disabled={loading}>
        {loading ? <><span className="spinner"></span> בונה מערכת...</> : "בניית מערכת"}
      </button>
      {loading && <p className="hint">בפעם הראשונה אחרי הפסקה זה יכול לקחת עד חצי דקה</p>}
      {updated && <p className="hint">נתוני הקורסים עודכנו בתאריך {updated.split("-").reverse().join(".")}</p>}    </div>
  );

  if (!Array.isArray(result)) {
    return (
      <div>
        <h1>בונה מערכת שעות</h1>
        {form}
        {result && <p className="error">{result.error}</p>}
      </div>
    );
  }

  const chosen = result[current];
  const schedule = chosen.options;

  function downloadIcs() {
    const text = makeIcs(schedule, names, semester);
    const file = new Blob([text], { type: "text/calendar" });
    const link = document.createElement("a");
    link.href = URL.createObjectURL(file);
    link.download = "schedule.ics";
    link.click();
  }
  function sameTimeGroup(slot, option, day) {
    const others = schedule.filter((other) => other.id !== option.id &&
      other.slots.some((s) => s.day === day && s.start < slot.end && slot.start < s.end));
    return [option, ...others].sort((a, b) => a.id.localeCompare(b.id));
  }

  function leftFor(slot, option, day) {
    const group = sameTimeGroup(slot, option, day);
    return `calc(${(100 / group.length) * group.indexOf(option)}% + 3px)`;
  }

  function widthFor(slot, option, day) {
    const group = sameTimeGroup(slot, option, day);
    return `calc(${100 / group.length}% - 6px)`;
  }

  function isConflict(slot, option, day) {
    return sameTimeGroup(slot, option, day).length > 1;
  }

  const hasConflict = schedule.some((option) =>
    option.slots.some((slot) => isConflict(slot, option, slot.day)));
  const missing = courses
    .split(",")
    .map((c) => c.trim())
    .filter((c) => c !== "")
    .filter((code) => !schedule.some((option) => option.id.split("/")[0] === code));

  return (
    <div>
      <h1>בונה מערכת שעות</h1>
      {form}
      {missing.length > 0 && <p className="error">לא שובצו כי לא נלמדים בסמסטר הזה: {missing.map((c) => names[c] || c).join(", ")}</p>}

      <div className="card summary" style={{ marginTop: 20 }}>
        <button className="arrow" disabled={current === 0} onClick={() => setCurrent(current - 1)}>→</button>
        <div className="stats">
          <div><b>מערכת {current + 1} מתוך {result.length}</b></div>
          <div className="stat"><span>{chosen.days}</span>ימי לימוד</div>
          <div className="stat"><span>{Math.floor(chosen.gaps / 60)}:{String(chosen.gaps % 60).padStart(2, "0")}</span>שעות חלונות</div>
          <div className="stat"><span>{chosen.score}</span>ציון מתוך 10</div>
                    {hasConflict && <div className="stat" style={{ color: "#b91c1c", background: "#fef2f2" }}> יש חפיפה⚠️</div>}
        </div>
        <button className="arrow" disabled={current === result.length - 1} onClick={() => setCurrent(current + 1)}>←</button>
      </div>
            <button className="primary" style={{ marginBottom: 20 }} onClick={downloadIcs}>📅 הוספה ליומן</button>

      <div className="card week">
        <div className="hours" style={{ width: 50, height: HOURS.length * 60 * SCALE + 30 }}>
          {HOURS.map((h, i) => (
            <div key={h} style={{ position: "absolute", top: 30 + i * 60 * SCALE, fontSize: 12, color: "#6b7280" }}>{h}:00</div>
          ))}
        </div>
        {DAYS.map((name, day) => (
          <div key={day} style={{ flex: 1, minWidth: 110, position: "relative", borderRight: "1px solid #eee", height: HOURS.length * 60 * SCALE + 30 }}>
            <div style={{ textAlign: "center", fontWeight: "bold", height: 30, color: "#4338ca" }}>{name}</div>
            {HOURS.map((h, i) => (
              <div key={"line" + h} style={{ position: "absolute", top: 30 + i * 60 * SCALE, left: 0, right: 0, borderTop: "1px solid #f0f0f5" }} />
            ))}
            {schedule.flatMap((option) =>
              option.slots.filter((slot) => slot.day === day).map((slot, i) => (
                <div key={option.id + i}
                  title={`${names[option.id.split("/")[0]] || ""}\n${option.kind}\n${option.tags.join(", ")}\n${slot.place}`}
                  style={{
                    position: "absolute",
                    top: 30 + (slot.start - HOURS[0] * 60) * SCALE,
                    height: (slot.end - slot.start) * SCALE,
                    left: leftFor(slot, option, day),
                    width: widthFor(slot, option, day),
                    border: isConflict(slot, option, day) ? "2px solid #ef4444" : "none",
                    background: colorFor(option.id.split("/")[0]),
                    borderRadius: 8, padding: 5, fontSize: 11, lineHeight: 1.25,
                    overflow: "hidden", boxSizing: "border-box",
                    boxShadow: "0 2px 6px rgba(0,0,0,0.08)",
                  }}>
                  <b>{names[option.id.split("/")[0]] || option.id.split("/")[0]}</b>
                  <div>{option.kind} · {slot.place}</div>
                  <div style={{ color: "#555" }}>{option.tags.join(", ")}</div>
                </div>
              ))
            )}
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;