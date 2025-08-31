from typing import List, Optional, Tuple
from database.connection import prisma
from notes.schemas import NoteCreate, NoteUpdate, NoteResponse
from shared.exceptions import NotFoundException, ConflictException
from datetime import datetime

class NotesService:
    
    @staticmethod
    async def create_note(note_data: NoteCreate, owner_id: int) -> NoteResponse:
        """Create a new note"""
        note = await prisma.note.create(
            data={
                "title": note_data.title,
                "content": note_data.content,
                "ownerId": owner_id
            }
        )
        
        return NoteResponse(
            id=note.id,
            title=note.title,
            content=note.content,
            created_at=note.createdAt,
            updated_at=note.updatedAt,
            owner_id=note.ownerId
        )
    
    @staticmethod
    async def get_user_notes(
        owner_id: int, 
        page: int = 1, 
        per_page: int = 10
    ) -> Tuple[List[NoteResponse], int]:
        """Get paginated notes for a user"""
        skip = (page - 1) * per_page
        
        # Get notes with separate queries (Prisma Python doesn't have find_many_and_count)
        notes = await prisma.note.find_many(
            where={"ownerId": owner_id},
            skip=skip,
            take=per_page,
            order={"updatedAt": "desc"}
        )
        
        # Get total count separately
        total = await prisma.note.count(
            where={"ownerId": owner_id}
        )
        
        note_responses = [
            NoteResponse(
                id=note.id,
                title=note.title,
                content=note.content,
                created_at=note.createdAt,
                updated_at=note.updatedAt,
                owner_id=note.ownerId
            )
            for note in notes
        ]
        
        return note_responses, total
    
    @staticmethod
    async def get_note_by_id(note_id: int, owner_id: int) -> NoteResponse:
        """Get a specific note by ID (only if owned by user)"""
        note = await prisma.note.find_first(
            where={
                "id": note_id,
                "ownerId": owner_id
            }
        )
        
        if not note:
            raise NotFoundException("Note not found or access denied")
        
        return NoteResponse(
            id=note.id,
            title=note.title,
            content=note.content,
            created_at=note.createdAt,
            updated_at=note.updatedAt,
            owner_id=note.ownerId
        )
    
    @staticmethod
    async def update_note(
        note_id: int, 
        note_update: NoteUpdate, 
        owner_id: int
    ) -> NoteResponse:
        """Update a note with optimistic locking to prevent race conditions"""
        
        # First, get the current note
        current_note = await prisma.note.find_first(
            where={
                "id": note_id,
                "ownerId": owner_id
            }
        )
        
        if not current_note:
            raise NotFoundException("Note not found or access denied")
        
        # RACE CONDITION MITIGATION: Optimistic locking
        # If client provides updated_at, check if note was modified by another process
        if note_update.updated_at:
            if current_note.updatedAt != note_update.updated_at:
                raise ConflictException(
                    "Note has been modified by another user. Please refresh and try again."
                )
        
        # Prepare update data (only include fields that are being updated)
        update_data = {}
        if note_update.title is not None:
            update_data["title"] = note_update.title
        if note_update.content is not None:
            update_data["content"] = note_update.content
        
        if not update_data:
            # No changes to make, return current note
            return NoteResponse(
                id=current_note.id,
                title=current_note.title,
                content=current_note.content,
                created_at=current_note.createdAt,
                updated_at=current_note.updatedAt,
                owner_id=current_note.ownerId
            )
        
        # Update the note (updatedAt will be automatically set by Prisma)
        updated_note = await prisma.note.update(
            where={"id": note_id},
            data=update_data
        )
        
        return NoteResponse(
            id=updated_note.id,
            title=updated_note.title,
            content=updated_note.content,
            created_at=updated_note.createdAt,
            updated_at=updated_note.updatedAt,
            owner_id=updated_note.ownerId
        )
    
    @staticmethod
    async def delete_note(note_id: int, owner_id: int) -> bool:
        """Delete a note (only if owned by user)"""
        note = await prisma.note.find_first(
            where={
                "id": note_id,
                "ownerId": owner_id
            }
        )
        
        if not note:
            raise NotFoundException("Note not found or access denied")
        
        await prisma.note.delete(where={"id": note_id})
        return True