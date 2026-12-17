import { useEffect, useState } from "react";
import Create from "./components/Create.jsx";
import Edit from "./components/Edit.jsx";
import "./App.css";

export default function App() {
  const [notes, setNotes] = useState([]);
  const [selectedId, setSelectedId] = useState(null);
  const [editingId, setEditingId] = useState(null);
  const [showCreate, setShowCreate] = useState(false);

  // load once, when the page opens
  useEffect(() => {
    fetch("/api/notes")
      .then((res) => {
        if (!res.ok) throw new Error(`Load failed: ${res.status}`);
        return res.json();
      })
      .then(setNotes)
      .catch(console.error);
  }, []);

  // worked out from the list, so it's never out of date
  const editingNote = notes.find((n) => n.id === editingId);

  const toggleNote = (id) =>
    setSelectedId((current) => (current === id ? null : id));

  const handleCreated = (created) => {
    setNotes((current) => [...current, created]);
    setShowCreate(false);
  };

  const handleUpdated = (updated) => {
    setNotes((current) =>
      current.map((n) => (n.id === updated.id ? updated : n))
    );
    setEditingId(null);
  };

  const handleDelete = async (id) => {
    try {
      const res = await fetch(`/api/notes/${id}`, { method: "DELETE" });
      if (!res.ok) throw new Error(`Delete failed: ${res.status}`);
      setNotes((current) => current.filter((n) => n.id !== id));
      if (editingId === id) setEditingId(null);
    } catch (error) {
      console.error(error);
    }
  };

   return (
    <>
      <nav className="navbar">
        <span className="brand">Note Taker</span>
        <button
          type="button"
          onClick={() => {
            // if editing, leave edit mode and open the new note form
            setShowCreate((open) => (editingNote ? true : !open));
            setEditingId(null);
          }}
        >
          {showCreate && !editingNote ? "Close" : "+ Add note"}
        </button>
      </nav>

      <main className="note-taker-main">
        <section className="note-list">
          <h2>Notes</h2>
          <ul>
            {notes.map((note) => (
              <li key={note.id} onClick={() => toggleNote(note.id)}>
                <h3>{note.title}</h3>
                {selectedId === note.id && (
                  <div onClick={(e) => e.stopPropagation()}>
                    <p>{note.body}</p>
                    <button
                      type="button"
                      onClick={() => {
                        setEditingId(note.id);
                        setShowCreate(false);
                      }}
                    >
                      Edit
                    </button>{" "}
                    <button type="button" onClick={() => handleDelete(note.id)}>
                      Delete
                    </button>
                  </div>
                )}
              </li>
            ))}
          </ul>
        </section>

        <section className="note-editor">
          {editingNote ? (
            <>
              <Edit key={editingNote.id} note={editingNote} onUpdate={handleUpdated} />
              <button type="button" onClick={() => setEditingId(null)}>
                Cancel
              </button>
            </>
          ) : showCreate ? (
            <Create onCreate={handleCreated} />
          ) : (
            <p className="empty">Select a note, or add a new one.</p>
          )}
        </section>
      </main>
    </>
  );
}
