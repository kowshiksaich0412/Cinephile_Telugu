"""Optional local packaging only. The website itself needs no Python or build step."""
from pathlib import Path
import shutil
import zipfile
import tempfile

ROOT = Path(__file__).resolve().parents[1]
DEST = ROOT / 'dist'
DIRECTORIES = ('movie-news', 'reviews', 'ott', 'box-office', 'cinema-analysis',
               'editorials', 'exclusive', 'upcoming-movies')

def public_files():
    # Explicit allowlist: never copy the workspace recursively.
    files = list(ROOT.glob('*.html'))
    files += [ROOT / 'robots.txt', ROOT / 'sitemap.xml', ROOT / '_headers']
    for directory in DIRECTORIES:
        files += list((ROOT / directory).glob('*.html'))
    for path in (ROOT / 'assets').rglob('*'):
        if path.name == 'sample-poster.svg': continue  # Local template artwork only.
        if path.is_file() and path.suffix.lower() in {'.css', '.js', '.svg', '.png', '.jpg', '.jpeg', '.webp', '.avif', '.ico'}:
            files.append(path)
    for path in sorted(files):
        if path.is_symlink() or not path.resolve().is_relative_to(ROOT):
            raise ValueError(f'Unsafe public source: {path}')
    return sorted(files)

def checked(path):
    resolved=path.resolve()
    if resolved==ROOT.resolve() or not resolved.is_relative_to(ROOT.resolve()) or path.is_symlink():
        raise ValueError(f'Unsafe output target: {path}')
    return resolved

def main():
    # Assemble a fresh allowlisted tree before touching the last good output.
    sources=public_files()
    for source in sources:
        if not source.is_file():raise ValueError(f'Missing public file: {source}')
    local=checked(ROOT/'.local');local.mkdir(exist_ok=True)
    stage=Path(tempfile.mkdtemp(prefix='public-build-',dir=local))
    checked(stage)
    if stage.parent!=local or not stage.name.startswith('public-build-'):raise ValueError('Unexpected staging directory')
    site=stage/'site';site.mkdir();backup=stage/'previous-output';switched=False;promoted=False
    try:
        for source in sources:
            target=site/source.relative_to(ROOT);target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
        staged_zip=stage/'public-site.zip'
        with zipfile.ZipFile(staged_zip,'w',zipfile.ZIP_DEFLATED) as archive:
            for source in sources:
                relative=source.relative_to(ROOT)
                archive.write(site/relative,relative.as_posix())
        with zipfile.ZipFile(staged_zip) as archive:
            if archive.testzip() is not None:raise ValueError('Public ZIP integrity check failed')
        checked(DEST);checked(ROOT/'public-site.zip');checked(backup);checked(site)
        try:
            if DEST.exists():
                if not DEST.is_dir():raise ValueError('dist must be a directory')
                DEST.rename(backup);switched=True
            site.rename(DEST);promoted=True
            staged_zip.replace(ROOT/'public-site.zip')
        except Exception:
            if promoted:
                checked(DEST);DEST.rename(stage/'failed-output')
            if switched:
                checked(backup);backup.rename(DEST)
            raise
    finally:
        # Only this uniquely named, resolved workspace staging directory is removed.
        resolved=checked(stage)
        if resolved.parent!=local or not resolved.name.startswith('public-build-'):raise ValueError('Unsafe staging cleanup')
        shutil.rmtree(resolved)
    print(f'Prepared {len(sources)} public files in dist/ and public-site.zip. Screenshots, drafts, reports, templates, template artwork and local scripts excluded. No backup clutter retained.')

if __name__ == '__main__':
    main()
