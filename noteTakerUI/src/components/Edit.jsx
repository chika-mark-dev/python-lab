import React from "react";
export default function Edit({ note, onUpdate }) {
    const [editedNote, setEditedNote] = React.useState({ title: note.title, body: note.body });

    const handleChange = (event) => {
        const { name, value } = event.target;
        setEditedNote({ ...editedNote, [name]: value });
    };

    const handleSubmit = async (event) => {
        event.preventDefault();

        try {
            const response = await fetch(`/api/notes/${note.id}`, {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(editedNote),
            });

            if (!response.ok) {
                console.error("Update failed:", response.status);
                return;
            }

            const data = await response.json();
            console.log("Note updated:", data);
            onUpdate(data);
        } catch (error) {
            console.error("Error updating note:", error);
        }
    };

    return (
        <div>
            <h2>Edit Note</h2>
            <form onSubmit={handleSubmit}>
                <label htmlFor="title">Title:</label>
                <input id="title" name="title" value={editedNote.title} onChange={handleChange} required />

                <label htmlFor="body">Body:</label>
                <textarea id="body" name="body" value={editedNote.body} onChange={handleChange} required />

                <button type="submit">Update Note</button>
            </form>
        </div>
    );
}   