"""Verified whole-tree copy used for the project-local storage upgrade."""
from hashlib import sha256
from pathlib import Path
import shutil
from django.core.exceptions import ValidationError


def copy_tree_verified(source,destination):
    source=Path(source).resolve();destination=Path(destination).resolve()
    if source==destination or destination.is_relative_to(source):raise ValidationError('Invalid storage relocation.')
    if not source.is_dir():raise ValidationError('Original storage folder is unavailable.')
    files=[]
    for path in sorted(source.rglob('*')):
        if path.is_symlink() or not path.resolve().is_relative_to(source):raise ValidationError('Storage relocation cannot follow symbolic links.')
        target=destination/path.relative_to(source)
        if path.is_dir():target.mkdir(parents=True,exist_ok=True);continue
        before=path.stat();data=path.read_bytes();after=path.stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):raise ValidationError('A file is being saved; retry relocation when Excel saves finish.')
        digest=sha256(data).hexdigest()
        target.parent.mkdir(parents=True,exist_ok=True)
        if target.exists():
            if sha256(target.read_bytes()).hexdigest()!=digest:raise ValidationError('Destination has different bytes: '+str(path.relative_to(source)))
        else:
            with target.open('xb') as output:output.write(data)
            shutil.copystat(path,target)
        if sha256(target.read_bytes()).hexdigest()!=digest:raise ValidationError('Relocation hash mismatch.')
        files.append({'path':path.relative_to(source).as_posix(),'sha256':digest,'size':len(data)})
    return files
