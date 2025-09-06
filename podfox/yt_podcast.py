import re
import sys
import requests
import feedparser

CHANNEL_FEED_PREFFIX = "https://www.youtube.com/feeds/videos.xml?channel_id={channel_id}"
PLAYLIST_FEED_PREFFIX = "https://www.youtube.com/feeds/videos.xml?playlist_id={playlist_id}"


def get_feed_by_channel(channel_id: str) -> str:
    return str(CHANNEL_FEED_PREFFIX).replace("{channel_id}", channel_id)


def get_feed_by_playlist(playlist_id: str) -> str:
    return str(PLAYLIST_FEED_PREFFIX).replace("{playlist_id}", playlist_id)


def main():
    feed_url = None

    if not sys.argv[1]: return

    link = sys.argv[1]

    # Try to get the channel id
    try:
        channel_id = re.search(r"\?[\w]+\=(\w+)?", link).group(1)
        print("Channel ID:", channel_id)
        feed_url = get_feed_by_channel(channel_id)
        print("Feed URL:", feed_url)
    except Exception as e:
        print("URL given not a valid channel URL.", e)

    # Or, try to get the playlist id
    try:
        playlist_id = re.search(r"\?list[\\]?\=(\w+)?", link).group(1)
        print("Playlist ID:", playlist_id)
        feed_url = get_feed_by_playlist(playlist_id)
        print("Feed URL:", feed_url)
    except Exception as e:
        print("URL given not a valid playlist URL.", e)


    if (not feed_url):
        error("Not feed can be computed from URL. Exiting")
        return

    feed = feedparser.parse(feed_url)

    print(feed.entries)


# TODO: make a module import in main when a youtune url is pass
if __name__ == "__main__":
    main()

