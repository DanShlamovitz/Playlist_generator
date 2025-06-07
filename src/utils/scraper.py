DISCOGS_API_KEY = "REMOVED"

import discogs_client
import time
import csv
import numpy as np

d = discogs_client.Client('Playlist Generator', user_token=DISCOGS_API_KEY)

START_ID = 1
END_ID = 1000000  # Or however far you want to go

ids = [i for i in range(1, 16000000)]
np.random.shuffle(ids)

with open('data/scraped_songs.csv', 'w', newline='') as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=[
        'release_id', 'release_title', 'year', 'artist', 'genres', 'styles', 'track_title', 'track_position'
    ])
    writer.writeheader()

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
            print(f"✅ Release {release_id} processed.")
        except Exception as e:
            print(f"❌ Release {release_id} skipped: {e}")
        time.sleep(1.1)  # Stay within rate limits