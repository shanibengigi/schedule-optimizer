import { useState, useEffect } from "react";
const DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri"];
const HOURS = [8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20];

function App() {
  const [result, setResult] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/schedule?courses=67109,67504&semester=2")
      .then((response) => response.json())
      .then((data) => setResult(data));
  }, []);

  if (!Array.isArray(result)) {
    return <h1>Loading...</h1>;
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