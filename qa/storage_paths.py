"""Pure path resolution shared by application storage and paired backups."""
from pathlib import Path, PurePosixPath

def archive_root_for(workspace,base_dir,configured=None):
    workspace=Path(workspace).resolve()
    # Alternate roots (including isolated tests) remain self-contained by default.
    result=Path(configured).resolve() if configured else (Path(base_dir)/'Archive' if workspace==Path(base_dir).resolve()/'AllSites' else workspace/'.archive').resolve()
    if result==workspace or workspace.is_relative_to(result):raise ValueError('Archive must not contain the operational storage root.')
    if result.is_symlink() or result.is_junction():raise ValueError('Archive root cannot be a linked directory.')
    return result

def checked(root,relative):
    root=Path(root).resolve();part=PurePosixPath(relative)
    if not relative or part.is_absolute() or '\\' in relative or any(p in ('..','.') for p in relative.split('/')):raise ValueError('Invalid managed storage path.')
    result=root.joinpath(*part.parts)
    if result==root:raise ValueError('Storage root is not a file path.')
    current=root
    for piece in part.parts:
        current=current/piece
        if current.is_symlink() or current.is_junction():raise ValueError('Linked storage paths are not supported.')
    if not result.resolve().is_relative_to(root):raise ValueError('Storage path escapes its root.')
    return result

def resolve(relative,workspace,archive,archived=False):
    original=checked(workspace,relative);saved=checked(archive,relative)
    history=relative.split('/')[0] in {'_History','preparations'}
    return saved if archived or (history and not original.exists()) else original
