DISCOGS_API_KEY = "REMOVED"

import discogs_client
import time
import csv
import numpy as np
import os

d = discogs_client.Client('Playlist Generator', user_token=DISCOGS_API_KEY)

START_ID = 1
N_OF_RELEASES = 36000  # Or however far you want to go

np.random.seed(69)
# ids = [i for i in range(1, 16000000)]
ids = [367104, 2911293, 30706571, 2772432, 4138282, 16451196, 24112520, 7039135, 3909222, 1066534, 4330457, 7880465, 1879543, 4570366, 2643883]
np.random.shuffle(ids)

file_exists = os.path.isfile('data/scraped_songs.csv')

with open('data/test_scraped_songs.csv', 'a', newline='') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=[
        'release_id', 'release_title', 'year', 'artist', 'genres', 'styles', 'track_title', 'track_position'
    ])
    if not file_exists:
        writer.writeheader()
    i = 1
    for release_id in ids:
        try:
            release = d.release(release_id)
            for track in release.tracklist:
                writer.writerow({
                    'release_id': release_id,
                    'release_title': release.title,
                    'year': release.year,
                    'artist': ', '.join(str(a) for a in release.artists),
                    'genres': ', '.join(release.genres),
                    'styles': ', '.join(release.styles or []),
                    'track_title': track.title,
                    'track_position': track.position
                })
            print(f"✅ Release {release_id} processed. Element number {i}")
        except Exception as e:
            print(f"❌ Release {release_id} skipped: {e}. Element number {i}")
        i += 1
        time.sleep(1.1)  # Stay within rate limits