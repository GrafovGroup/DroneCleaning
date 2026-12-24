"""Small common components shared by all templates."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def data(key, fr=False):
    return json.loads((ROOT/'content'/('fr' if fr else 'en')/(key+'.json')).read_text())

NAMES = ['windows','solar','facade','pressure','roof','gutter']
ASSETS = {item['slug']:file for fr in (False,True) for item,file in zip(data('services',fr),NAMES)}
def service_image(slug):
    return '/media/'+ASSETS[slug]+'.webp'

paths = {
    'arrow':'M5 19 19 5M5 5h14v14',
    'right':'M3.5 12h17M13 4.5l7.5 7.5-7.5 7.5',
    'check':'M4 12l5 5L20 6',
    'chevron':'M6 9l6 6 6-6',
    'clock':'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M12 6v6l4 2',
    'menu':'M2 5h20M2 12h20M2 19h20',
    'close':'M5 5l14 14M19 5 5 19',
    'play':'M6 3v18l15-9z',
    'search':'M17.5 10a7.5 7.5 0 1 1-15 0 7.5 7.5 0 1 1 15 0M16 16l6 6',
    'pin':'M20 10c0 5-8 12-8 12s-8-7-8-12a8 8 0 1 1 16 0ZM15 10a3 3 0 1 1-6 0 3 3 0 1 1 6 0',
    'building':'M1 21h22M4 21V3h10v18M14 8h6v13M8 7h2M8 11h2M8 15h2',
    'drone':'M6 6l12 12M18 6 6 18M9 5a4 4 0 1 0-4 4M15 5a4 4 0 1 1 4 4M5 15a4 4 0 1 0 4 4M15 19a4 4 0 1 0 4-4',
    'shield':'M12 2 3 6v5c0 6 6 10 9 11 3-1 9-5 9-11V6zM8 12l3 3 5-6',
    'ruler':'M2 16 16 2l6 6L8 22zM6 12l3 3m1-7 2 2m2-6 3 3',
    'calendar':'M3 5h18v16H3zM7 2v6M17 2v6M3 11h18',
    'globe':'M22 12a10 10 0 1 1-20 0 10 10 0 1 1 20 0M2 12h20M12 2q-9 10 0 20 9-10 0-20',
    'droplet':'M12 2C10 6 4.5 10 4.5 14.5a7.5 7.5 0 0 0 15 0C19.5 10 14 6 12 2ZM8 15q.3 3 3 3.5',
    'windows':'M3 3h18v18H3zM12 3v18M3 12h18M6 9l3-3M15 18l3-3',
    'solar':'M4 9h16l2 11H2zM10 9 8 20M14 9l2 11M3 14h18M9 6a3 3 0 0 1 6 0M12 1v.5M6 2l1 1M18 2l-1 1',
    'facade':'M3 21h18M5 21V6l9-4v19M14 9l5 2v10M9 8v1M9 13v1M9 18v1',
    'pressure':'M2 15l5-5 4 4-5 6zM9 12l6-6M13 4l4 4M16 2l1-1M21 3l-2 2M21 8l2-1M10 22h12',
    'roof':'M2 13 12 3l10 10M5 10v10h14V10M15 6V4h4v6M9 20v-6h6v6',
    'gutter':'M2 5h20v3H2zM4 8c0 6 3 7 7 7v7M20 8c0 3-1 6-5 7v7M5 19v1',
}
def icon(name):
    d = paths[ASSETS.get(name,name)]
    return f'<svg class="ico" width="1em" height="1em" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"/></svg>'

arrow = icon('arrow').replace('class="ico"', 'class="ico arrow"')
