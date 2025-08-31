from fastapi import APIRouter, Depends, status, Query
from typing import List
from notes.schemas import NoteCreate, NoteUpdate, NoteResponse, NoteListResponse
from notes.service import NotesService
from shared.dependencies import get_current_user
import math

router = APIRouter()

@router.post("", response_model=NoteResponse, status_code=status.HTTP_201_CREATED)
async def create_note(
    note_data: NoteCreate,
    current_user = Depends(get_current_user)
):
    """Create a new note"""
    return await NotesService.create_note(note_data, current_user.id)

@router.get("", response_model=NoteListResponse)
async def get_notes(
    page: int = Query(1, ge=1, description="Page number"),
    per_page: int = Query(10, ge=1, le=100, description="Items per page"),
    current_user = Depends(get_current_user)
):
    """Get paginated notes for the current user"""
    notes, total = await NotesService.get_user_notes(current_user.id, page, per_page)
    
    total_pages = math.ceil(total / per_page)
    
    return NoteListResponse(
        notes=notes,
        total=total,
        page=page,
        per_page=per_page,
        has_next=page < total_pages,
        has_prev=page > 1
    )

@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: int,
    current_user = Depends(get_current_user)
):
    """Get a specific note by ID"""
    return await NotesService.get_note_by_id(note_id, current_user.id)

@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int,
    note_update: NoteUpdate,
    current_user = Depends(get_current_user)
):
    """Update a note with race condition protection"""
    return await NotesService.update_note(note_id, note_update, current_user.id)

@router.delete("/{note_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_note(
    note_id: int,
    current_user = Depends(get_current_user)
):
    """Delete a note"""
    await NotesService.delete_note(note_id, current_user.id)
    return None