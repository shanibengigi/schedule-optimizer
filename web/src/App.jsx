import { useState, useEffect } from "react";

function App() {
  const [result, setResult] = useState(null);

  useEffect(() => {
    fetch("http://127.0.0.1:8000/schedule?courses=67109,67504&semester=2")
      .then((response) => response.json())
      .then((data) => setResult(data));
  }, []);

  return (
    <div>
      <h1>Schedule Optimizer</h1>
      <pre>{JSON.stringify(result, null, 2)}</pre>
    </div>
  );
}

export default App;