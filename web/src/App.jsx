import { useState } from "react";

const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri"];
const HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];
const TextBox = "input";

function App() {
  const [result, setResult] = useState(null);
  const [courses, setCourses] = useState("67109,67504");
  const [semester, setSemester] = useState("2");

  function loadSchedule() {
    fetch(`http://127.0.0.1:8000/schedule?courses=${courses}&semester=${semester}`)
      .then((response) => response.json())
      .then((data) => setResult(data));
  }

  const form = (
    <div>
      <TextBox value={courses} onChange={(e) => setCourses(e.target.value)} />
      <select value={semester} onChange={(e) => setSemester(e.target.value)}>
        <option value="1">Semester A</option>
        <option value="2">Semester B</option>
      </select>
      <button onClick={loadSchedule}>Build schedule</button>
    </div>
  );

  if (!Array.isArray(result)) {
    return (
      <div>
        <h1>Schedule Optimizer</h1>
        {form}
        {result && <p>{result.error}</p>}
      </div>
    );
  }

  function groupsAt(day, hour) {
    return result.filter((option) =>
      option.slots.some(
        (slot) => slot.day === day && slot.start < (hour + 1) * 60 && slot.end > hour * 60
      )
    );
  }

  return (
    <div>
      <h1>Schedule Optimizer</h1>
      {form}
      <table border="1">
        <thead>
          <tr>
            <th></th>
            {DAYS.map((name) => <th key={name}>{name}</th>)}
          </tr>
        </thead>
        <tbody>
          {HOURS.map((hour) => (
            <tr key={hour}>
              <td>{hour}:00</td>
              {DAYS.map((name, day) => (
                <td key={day}>
                  {groupsAt(day, hour).map((option) => (
                    <div key={option.id}>{option.id}</div>
                  ))}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default App;