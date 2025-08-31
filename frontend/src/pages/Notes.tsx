import { useState, useEffect } from 'react'
import { useAuth } from '../contexts/AuthContext'
import NoteCard from '../components/NoteCard'
import NoteForm from '../components/NoteForm'

interface Note {
  id: number
  title: string
  content: string
  created_at: string
  updated_at: string
  owner_id: number
}

const API_BASE_URL = 'http://localhost:8000'

function Notes() {
  const [notes, setNotes] = useState<Note[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [showForm, setShowForm] = useState(false)
  const [editingNote, setEditingNote] = useState<Note | null>(null)
  const { token } = useAuth()

  const fetchNotes = async () => {
    try {
      const response = await fetch(`${API_BASE_URL}/notes`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        const data = await response.json()
        setNotes(data.notes)
      } else {
        setError('Failed to fetch notes')
      }
    } catch (err) {
      setError('Network error')
    } finally {
      setLoading(false)
    }
  }

  const handleDeleteNote = async (noteId: number) => {
    if (!confirm('Are you sure you want to delete this note?')) return

    try {
      const response = await fetch(`${API_BASE_URL}/notes/${noteId}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`
        }
      })

      if (response.ok) {
        setNotes(notes.filter(note => note.id !== noteId))
      } else {
        setError('Failed to delete note')
      }
    } catch (err) {
      setError('Network error')
    }
  }

  const handleNoteSubmit = async (title: string, content: string) => {
    try {
      if (editingNote) {
        // Update existing note
        const response = await fetch(`${API_BASE_URL}/notes/${editingNote.id}`, {
          method: 'PUT',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ title, content })
        })

        if (response.ok) {
          const updatedNote = await response.json()
          setNotes(notes.map(note => 
            note.id === editingNote.id ? updatedNote : note
          ))
        }
      } else {
        // Create new note
        const response = await fetch(`${API_BASE_URL}/notes`, {
          method: 'POST',
          headers: {
            'Content-Type': 'application/json',
            'Authorization': `Bearer ${token}`
          },
          body: JSON.stringify({ title, content })
        })

        if (response.ok) {
          const newNote = await response.json()
          setNotes([newNote, ...notes])
        }
      }

      setShowForm(false)
      setEditingNote(null)
    } catch (err) {
      setError('Failed to save note')
    }
  }

  const handleEditNote = (note: Note) => {
    setEditingNote(note)
    setShowForm(true)
  }

  const handleCancelForm = () => {
    setShowForm(false)
    setEditingNote(null)
  }

  useEffect(() => {
    fetchNotes()
  }, [])

  if (loading) {
    return (
      <div className="flex justify-center items-center py-12">
        <div className="text-gray-600">Loading notes...</div>
      </div>
    )
  }

  return (
    <div className="max-w-4xl mx-auto">
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-800">My Notes</h1>
        <button 
          onClick={() => setShowForm(true)}
          className="bg-green-500 hover:bg-green-600 text-white px-6 py-3 rounded-lg font-medium transition-colors flex items-center gap-2"
        >
          <span className="text-lg">+</span>
          Add Note
        </button>
      </div>

      {error && (
        <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded mb-6">
          {error}
        </div>
      )}

      {showForm && (
        <NoteForm
          initialTitle={editingNote?.title || ''}
          initialContent={editingNote?.content || ''}
          onSubmit={handleNoteSubmit}
          onCancel={handleCancelForm}
          isEditing={!!editingNote}
        />
      )}

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {notes.length === 0 ? (
          <div className="col-span-full text-center py-12">
            <div className="text-gray-500">
              <div className="text-6xl mb-4">📝</div>
              <p className="text-lg">No notes yet. Create your first note!</p>
            </div>
          </div>
        ) : (
          notes.map(note => (
            <NoteCard
              key={note.id}
              note={note}
              onEdit={handleEditNote}
              onDelete={handleDeleteNote}
            />
          ))
        )}
      </div>
    </div>
  )
}

export default Notes