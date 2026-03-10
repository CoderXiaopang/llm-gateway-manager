import { useState } from 'react';

function App() {
  const [count, setCount] = useState(0);

  return (
    <div style={{ padding: '50px', textAlign: 'center' }}>
      <h1>✅ React is Working!</h1>
      <p>Counter: {count}</p>
      <button onClick={() => setCount(count + 1)}>
        Click me
      </button>
      <hr />
      <div style={{ marginTop: '20px' }}>
        <p>If you see this, React is rendering correctly.</p>
        <p>Now we can debug the actual app...</p>
      </div>
    </div>
  );
}

export default App;
