import { useState, useEffect } from "react";

const DAYS = ["ראשון", "שני", "שלישי", "רביעי", "חמישי"];
const HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const SCALE = 1.6;
const Field = "input";

function App() {
  const [result, setResult] = useState(null);
  const [courses, setCourses] = useState("67109,67504");
  const [semester, setSemester] = useState("2");
  const [daysOff, setDaysOff] = useState([]);
  const [earliest, setEarliest] = useState(8);
  const [latest, setLatest] = useState(20);
  const [names, setNames] = useState({});
  const [query, setQuery] = useState("");
  const [suggestions, setSuggestions] = useState([]);

  useEffect(() => {
    courses.split(",").map((c) => c.trim()).forEach((code) => {
      if (code.length === 5 && !(code in names)) {
        fetch(`http://127.0.0.1:8000/course/${code}`)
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
    fetch(`http://127.0.0.1:8000/search?q=${encodeURIComponent(query)}`)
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
function removeCourse(code){
  const listCodes = courses.split(",");
  const kept = listCodes.filter((c) => c !== code);
  setCourses(kept.join(","));
}
  function colorFor(code) {
    const listCodes = courses.split(",");
    const index = listCodes.indexOf(code)
    const hue = (index * 137.5) % 360;
    return `hsl(${hue}, 70%, 85%)`;
  }

  function toggleDay(day) {
    if (daysOff.includes(day)) {
      setDaysOff(daysOff.filter((d) => d !== day));
    } else {
      setDaysOff([...daysOff, day]);
    }
  }

  function loadSchedule() {
    const url =
      `http://127.0.0.1:8000/schedule?courses=${courses}&semester=${semester}` +
      `&days_off=${daysOff.join(",")}&earliest=${earliest * 60}&latest=${latest * 60}`;
    fetch(url)
      .then((response) => {
        if (!response.ok) throw new Error("server error");
        return response.json();
      })
      .then((data) => setResult(data))
      .catch(() => setResult({ error: "אין חיבור לשנתון. בדוק שאתה מחובר לרשת של האוניברסיטה ושהשרת רץ." }));
  }

  const form = (
    <div>
      <div>
        <Field placeholder="חיפוש קורס" value={query} onChange={(e) => setQuery(e.target.value)} />
        <ul>
          {suggestions.map((course) => (
            <li key={course.code}>
              <button onClick={() => addCourse(course)}>{course.code} {course.name}</button>
            </li>
          ))}
        </ul>
      </div>
      <div>
        <Field value={courses} onChange={(e) => setCourses(e.target.value)} />
        <select value={semester} onChange={(e) => setSemester(e.target.value)}>
          <option value="1">סמסטר א׳</option>
          <option value="2">סמסטר ב׳</option>
        </select>
      </div>
      <ul>
        {courses.split(",").map((c) => c.trim()).filter((c) => c !== "").map((code) => (
      <li key={code}>{code}: {names[code] || "..."} <button onClick={() => removeCourse(code)}>x</button></li>        ))}
      </ul>
      <div>
       העדפה לימי חופש:
        {DAYS.map((name, day) => (
          <label key={day} style={{ marginInline: 6 }}>
            <Field type="checkbox" checked={daysOff.includes(day)} onChange={() => toggleDay(day)} />
            {name}
          </label>
        ))}
      </div>
      <div>
        משעה
        <select value={earliest} onChange={(e) => setEarliest(Number(e.target.value))}>
          {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
        </select>
        עד
        <select value={latest} onChange={(e) => setLatest(Number(e.target.value))}>
          {HOURS.map((h) => <option key={h} value={h}>{h}:00</option>)}
        </select>
      </div>
      <button onClick={loadSchedule}>בניית מערכת</button>
    </div>
  );

  if (!Array.isArray(result)) {
    return (
      <div>
        <h1>בונה מערכת שעות</h1>
        {form}
        {result && <p>{result.error}</p>}
      </div>
    );
  }
  const missing = courses
    .split(",")
    .map((c) => c.trim())
    .filter((c) => c !== "")
    .filter((code) => !result.some((option) => option.id.split("/")[0] === code));

  return (
    <div>
      <h1>Schedule Optimizer</h1>
      {form}
      {missing.length > 0 && <p style={{ color: "#b00020" }}>לא שובצו כי לא נלמדים בסמסטר הזה: {missing.map((c) => names[c] || c).join(", ")}</p>}
            <div style={{ display: "flex", marginTop: 16 }}>
        <div style={{ width: 50, position: "relative",height: HOURS.length * 60 * SCALE + 30 }}>
          {HOURS.map((h, i) => (
            <div key={h} style={{ position: "absolute", top: 30 + i * 60 * SCALE, fontSize: 12 }}>{h}:00</div>
          ))}
        </div>
        {DAYS.map((name, day) => (
          <div key={day} style={{ flex: 1, position: "relative", borderLeft: "1px solid #ddd", height: HOURS.length * 60 * SCALE + 30 }}>
            <div style={{ textAlign: "center", fontWeight: "bold", height: 30 }}>{name}</div>
            {result.flatMap((option) =>
              option.slots.filter((slot) => slot.day === day).map((slot, i) => (
                <div key={option.id + i} style={{
                  position: "absolute",
                  top: 30 + (slot.start - HOURS[0] * 60) * SCALE,
                  height: (slot.end - slot.start) * SCALE,
                  left: 2, right: 2,
                  background: colorFor(option.id.split("/")[0]),
                  borderRadius: 6, padding: 4, fontSize: 12, lineHeight: 1.25,
                  overflow: "hidden", boxSizing: "border-box",
                }}>
                  <b>{names[option.id.split("/")[0]] || option.id.split("/")[0]}</b>
                  <div>{option.kind}</div>
                  <div>{option.tags.join(", ")}</div>
                  <div>{slot.place}</div>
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