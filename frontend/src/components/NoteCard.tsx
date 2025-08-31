interface Note {
  id: number
  title: string
  content: string
  created_at: string
  updated_at: string
  owner_id: number
}

interface NoteCardProps {
  note: Note
  onEdit: (note: Note) => void
  onDelete: (noteId: number) => void
}

function NoteCard({ note, onEdit, onDelete }: NoteCardProps) {
  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const truncateContent = (content: string, maxLength: number = 120) => {
    if (content.length <= maxLength) return content
    return content.substring(0, maxLength) + '...'
  }

  return (
    <div className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow duration-200 p-6 border border-gray-100">
      <div className="flex justify-between items-start mb-4">
        <h3 className="text-lg font-semibold text-gray-800 flex-1 mr-3 line-clamp-2">
          {note.title}
        </h3>
        <div className="flex gap-2 flex-shrink-0">
          <button 
            onClick={() => onEdit(note)}
            className="p-1 hover:bg-gray-100 rounded transition-colors"
            title="Edit note"
          >
            <span className="text-lg">✏️</span>
          </button>
          <button 
            onClick={() => onDelete(note.id)}
            className="p-1 hover:bg-red-50 rounded transition-colors"
            title="Delete note"
          >
            <span className="text-lg">🗑️</span>
          </button>
        </div>
      </div>
      
      <div className="mb-4">
        <p className="text-gray-600 text-sm leading-relaxed whitespace-pre-wrap">
          {truncateContent(note.content)}
        </p>
      </div>
      
      <div className="border-t border-gray-100 pt-3">
        <small className="text-xs text-gray-500">
          Updated: {formatDate(note.updated_at)}
        </small>
      </div>
    </div>
  )
}

export default NoteCard