import { useEffect, useState } from "react";

const API = "http://localhost:5000/api";

export default function App() {
  const [token, setToken] = useState(localStorage.getItem("ems_token") || "");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [employees, setEmployees] = useState([]);
  const [error, setError] = useState("");
  const [form, setForm] = useState({ employee_code: "", name: "", email: "", department: "", designation: "" });

  async function loadEmployees(authToken = token) {
    const response = await fetch(API + "/employees", { headers: { Authorization: "Bearer " + authToken } });
    if (!response.ok) throw new Error("Could not load employees. Check your role and API.");
    setEmployees(await response.json());
  }

  useEffect(() => { if (token) loadEmployees().catch(e => setError(e.message)); }, [token]);

  async function login(event) {
    event.preventDefault(); setError("");
    try {
      const response = await fetch(API + "/auth/login", {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ email, password })
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || "Login failed");
      localStorage.setItem("ems_token", data.token); setToken(data.token);
    } catch (e) { setError(e.message); }
  }

  async function addEmployee(event) {
    event.preventDefault(); setError("");
    try {
      const response = await fetch(API + "/employees", {
        method: "POST",
        headers: { "Content-Type": "application/json", Authorization: "Bearer " + token },
        body: JSON.stringify(form)
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.message || "Could not add employee");
      setForm({ employee_code: "", name: "", email: "", department: "", designation: "" });
      await loadEmployees();
    } catch (e) { setError(e.message); }
  }

  function logout() { localStorage.removeItem("ems_token"); setToken(""); setEmployees([]); }

  if (!token) return <main className="shell"><section className="panel narrow">
    <p className="eyebrow">EMPLOYEE OPERATIONS</p><h1>Welcome back</h1><p className="muted">Sign in to manage employee records.</p>
    <form onSubmit={login}><label>Email<input type="email" value={email} onChange={e => setEmail(e.target.value)} required /></label>
      <label>Password<input type="password" value={password} onChange={e => setPassword(e.target.value)} required minLength="8" /></label>
      <button>Sign in</button></form>{error && <p className="error">{error}</p>}
  </section></main>;

  return <main className="shell"><header><div><p className="eyebrow">WORKSPACE</p><h1>Employee Management</h1><p className="muted">Employee directory and operations overview</p></div><button className="secondary" onClick={logout}>Sign out</button></header>
    {error && <p className="error">{error}</p>}
    <section className="stats"><article className="panel"><span className="muted">Employees listed</span><strong>{employees.length}</strong></article><article className="panel"><span className="muted">System</span><strong>Connected</strong></article></section>
    <section className="panel"><h2>Add employee</h2><form className="employee-form" onSubmit={addEmployee}>
      {Object.keys(form).map(key => <label key={key}>{key.replace("_", " ")}<input value={form[key]} onChange={e => setForm({ ...form, [key]: e.target.value })} required={["employee_code","name","email"].includes(key)} /></label>)}
      <button>Add record</button></form></section>
    <section className="panel"><h2>Employee directory</h2><div className="table-wrap"><table><thead><tr><th>Code</th><th>Name</th><th>Email</th><th>Department</th><th>Designation</th><th>Status</th></tr></thead>
      <tbody>{employees.map(person => <tr key={person.id}><td>{person.employee_code}</td><td>{person.name}</td><td>{person.email}</td><td>{person.department}</td><td>{person.designation}</td><td>{person.status}</td></tr>)}</tbody></table></div></section>
  </main>;
}
