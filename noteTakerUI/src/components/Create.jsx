import { useState } from "react";

export default function Create({ onCreate }) {
  const [note, setNote] = useState({ title: "", body: "" });

  const handleChange = (event) => {
    const { name, value } = event.target;
    setNote({ ...note, [name]: value });
  };

  const handleSubmit = async (event) => {
    event.preventDefault();
    try {
      const res = await fetch("/api/notes", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(note),
      });
      if (!res.ok) throw new Error(`Create failed: ${res.status}`);
      onCreate(await res.json());
    } catch (error) {
      console.error(error);
    }
  };

  return (
    <div>
      <h2>New Note</h2>
      <form onSubmit={handleSubmit}>
        <label htmlFor="new-title">Title:</label>
        <input id="new-title" name="title" value={note.title} onChange={handleChange} required />

        <label htmlFor="new-body">Body:</label>
        <textarea id="new-body" name="body" value={note.body} onChange={handleChange} required />

        <button type="submit">Create Note</button>
      </form>
    </div>
  );
}